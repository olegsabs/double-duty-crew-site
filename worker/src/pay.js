// Card payment with an optional tip: doubledutycrew.com/pay/#<id>.
// POST /api/pay/new     the crew makes a pay link (Bearer LEADS_PULL_KEY)
// GET  /api/pay/list    the crew reads links, what was paid and the tip on its own (same key)
// POST /api/pay/void    the crew closes a link, e.g. the client paid cash (same key)
// GET  /api/pay?id=     what the client's page shows
// POST /api/pay         the client chose a tip: answers with a Stripe Checkout address
//
// The price lives here, never in the link or the browser. The browser sends only the tip choice.
// Stripe can't mix "customer chooses the amount" with another line, so the tip is chosen on our
// page and goes to Checkout as its own line, which keeps it apart from the work in the books.

const API = 'https://api.stripe.com/v1';
const API_VERSION = '2026-12-16.endive'; // pinned: the account default can change under us
const SITE_URL = 'https://doubledutycrew.com';
export const PERCENTS = [10, 20, 30];
const MIN_CENTS = 100;
const MAX_CENTS = 500000;
const MAX_SESSIONS = 25;
const KEEP = 400 * 86400;
const SESSION_LIFE = 12 * 3600;
const LANGS = ['en', 'es', 'ru', 'uk'];
const TIP_NAME = { en: 'Tip', es: 'Propina', ru: 'Чаевые', uk: 'Чайові' };
const LOCALE = { en: 'en', es: 'es', ru: 'ru', uk: 'auto' }; // Checkout has no Ukrainian

function json(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });
}

const text = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
const isId = (v) => typeof v === 'string' && /^[A-Za-z0-9_-]{16}$/.test(v);

function newId() {
  const b = crypto.getRandomValues(new Uint8Array(12));
  return btoa(String.fromCharCode(...b)).replace(/\+/g, '-').replace(/\//g, '_');
}

// The most a client can type by hand: stops $1290 meant as $12.90.
export const tipCap = (amount) => Math.max(amount, 10000);

// {percent: 10|20|30} or {cents: n}. Returns cents, or null for anything else.
export function tipCents(amount, tip) {
  if (!tip || typeof tip !== 'object') return null;
  if (tip.percent !== undefined) return PERCENTS.includes(tip.percent) ? Math.round(amount * tip.percent / 100) : null;
  return Number.isInteger(tip.cents) && tip.cents >= 0 && tip.cents <= tipCap(amount) ? tip.cents : null;
}

async function stripe(env, fetcher, method, path, form, idem) {
  const headers = { authorization: 'Bearer ' + env.STRIPE_KEY, 'stripe-version': API_VERSION };
  if (form) headers['content-type'] = 'application/x-www-form-urlencoded';
  if (idem) headers['idempotency-key'] = idem;
  const r = await fetcher(API + path, { method, headers, body: form ? new URLSearchParams(form).toString() : undefined });
  const out = await r.json();
  // Only the type and code: Stripe's message can carry a part of the key.
  if (!r.ok) throw new Error('stripe ' + r.status + ' ' + ((out.error && (out.error.code || out.error.type)) || ''));
  return out;
}

const load = async (env, id) => JSON.parse((await env.LEADS.get('pay:' + id)) || 'null');
const save = (env, rec) => env.LEADS.put('pay:' + rec.id, JSON.stringify(rec), { expirationTtl: KEEP });

function view(rec) {
  const out = { ok: true, title: rec.title, name: rec.name, lang: rec.lang, amount: rec.amount, cap: tipCap(rec.amount),
    percents: PERCENTS.map((p) => ({ percent: p, cents: tipCents(rec.amount, { percent: p }) })) };
  if (rec.paid) out.paid = { total: rec.amount + rec.paid.tip, tip: rec.paid.tip };
  if (rec.void) out.void = true;
  return out;
}

// Asks Stripe about every Checkout page of this link that is not known to be dead.
// With `close`, pages still open are expired, so a link never has two live payment pages.
async function settle(env, fetcher, rec, { extra, close } = {}) {
  if (rec.paid) return false;
  let changed = false;
  const ids = rec.sessions.filter((s) => !s.dead).map((s) => s.id);
  if (extra && !rec.sessions.some((s) => s.id === extra)) ids.push(extra);
  for (const sid of ids) {
    let s = await stripe(env, fetcher, 'GET', '/checkout/sessions/' + sid);
    if (!s.metadata || s.metadata.pay_id !== rec.id) continue;
    if (close && s.status === 'open') {
      try {
        s = await stripe(env, fetcher, 'POST', '/checkout/sessions/' + sid + '/expire', {});
      } catch (e) { // paid between the read and the expire: read it again
        s = await stripe(env, fetcher, 'GET', '/checkout/sessions/' + sid);
        if (s.status === 'open') throw e;
      }
    }
    if (s.status === 'complete' && s.payment_status === 'paid') {
      rec.paid = { at: new Date().toISOString(), tip: Number(s.metadata.tip_cents) || 0, total: s.amount_total, payment: s.payment_intent };
      return true;
    }
    const known = rec.sessions.find((x) => x.id === sid);
    if (known && s.status === 'expired') { known.dead = true; changed = true; }
  }
  return changed;
}

async function body(request) {
  const raw = await request.text();
  if (raw.length > 2000) return null;
  try {
    const b = JSON.parse(raw);
    return b && typeof b === 'object' ? b : null;
  } catch (e) { return null; }
}

async function makeLink(request, env) {
  const b = await body(request);
  if (!b) return json(400, { ok: false, error: 'json' });
  const title = text(b.title, 80);
  if (!title) return json(422, { ok: false, error: 'title' });
  if (!Number.isInteger(b.amount) || b.amount < MIN_CENTS || b.amount > MAX_CENTS) return json(422, { ok: false, error: 'amount' });
  const rec = {
    id: newId(), at: new Date().toISOString(), amount: b.amount, title, name: text(b.name, 40), ref: text(b.ref, 80),
    lang: LANGS.includes(b.lang) ? b.lang : 'en', sessions: [],
  };
  await save(env, rec);
  return json(200, { ok: true, id: rec.id, url: SITE_URL + '/pay/#' + rec.id });
}

async function show(url, env, fetcher) {
  const id = url.searchParams.get('id');
  const rec = isId(id) ? await load(env, id) : null;
  if (!rec) return json(404, { ok: false, error: 'not_found' });
  const s = url.searchParams.get('s') || '';
  const extra = /^cs_[A-Za-z0-9_]{10,200}$/.test(s) ? s : '';
  if (await settle(env, fetcher, rec, { extra })) await save(env, rec);
  return json(200, view(rec));
}

async function choose(request, env, fetcher) {
  if (request.headers.get('origin') !== SITE_URL) return json(403, { ok: false, error: 'origin' });
  const b = await body(request);
  const rec = b && isId(b.id) ? await load(env, b.id) : null;
  if (!rec) return json(404, { ok: false, error: 'not_found' });
  const tip = tipCents(rec.amount, b.tip);
  if (tip === null) return json(422, { ok: false, error: 'tip' });
  if (rec.paid || rec.void) return json(200, view(rec));
  if (rec.sessions.length >= MAX_SESSIONS) return json(429, { ok: false, error: 'limit' });

  await settle(env, fetcher, rec, { close: true });
  if (rec.paid) { await save(env, rec); return json(200, view(rec)); }

  const lang = LANGS.includes(b.lang) ? b.lang : rec.lang;
  const meta = { pay_id: rec.id, work_cents: rec.amount, tip_cents: tip, ref: rec.ref };
  const form = {
    mode: 'payment', locale: LOCALE[lang], client_reference_id: rec.id,
    'allowed_payment_method_types[0]': 'card', 'allowed_payment_method_types[1]': 'link',
    success_url: SITE_URL + '/pay/?s={CHECKOUT_SESSION_ID}#' + rec.id,
    cancel_url: SITE_URL + '/pay/#' + rec.id,
    expires_at: Math.floor(Date.now() / 1000) + SESSION_LIFE,
    'payment_intent_data[description]': rec.title + (rec.name ? ', ' + rec.name : ''),
  };
  const lines = [[rec.title, rec.amount]];
  if (tip) lines.push([TIP_NAME[lang], tip]);
  lines.forEach(([name, cents], i) => {
    form[`line_items[${i}][quantity]`] = 1;
    form[`line_items[${i}][price_data][currency]`] = 'usd';
    form[`line_items[${i}][price_data][unit_amount]`] = cents;
    form[`line_items[${i}][price_data][product_data][name]`] = name;
  });
  for (const [k, v] of Object.entries(meta)) {
    form[`metadata[${k}]`] = v;
    form[`payment_intent_data[metadata][${k}]`] = v;
  }
  const s = await stripe(env, fetcher, 'POST', '/checkout/sessions', form, 'pay:' + crypto.randomUUID());
  // Recorded before the client gets the address: a page nobody recorded is never paid.
  rec.sessions.push({ id: s.id });
  await save(env, rec);
  return json(200, { ok: true, url: s.url });
}

async function list(env, fetcher) {
  const out = [];
  let cursor;
  do {
    const page = await env.LEADS.list({ prefix: 'pay:', limit: 1000, cursor });
    for (const k of page.keys) {
      const rec = JSON.parse((await env.LEADS.get(k.name)) || 'null');
      if (!rec) continue;
      if (!rec.void && await settle(env, fetcher, rec)) await save(env, rec);
      out.push({ id: rec.id, at: rec.at, name: rec.name, title: rec.title, ref: rec.ref, amount: rec.amount, paid: rec.paid || null, void: !!rec.void });
    }
    cursor = page.list_complete === false ? page.cursor : undefined;
  } while (cursor);
  return json(200, { ok: true, links: out.sort((a, b) => (a.at < b.at ? 1 : -1)) });
}

async function closeLink(request, env, fetcher) {
  const b = await body(request);
  const rec = b && isId(b.id) ? await load(env, b.id) : null;
  if (!rec) return json(404, { ok: false, error: 'not_found' });
  await settle(env, fetcher, rec, { close: true });
  if (!rec.paid) rec.void = true;
  await save(env, rec);
  return json(200, view(rec));
}

// Returns null for a path that is not ours.
export async function handlePay(request, env, fetcher) {
  const url = new URL(request.url);
  const route = request.method + ' ' + url.pathname;
  const crew = { 'POST /api/pay/new': makeLink, 'GET /api/pay/list': (r, e, f) => list(e, f), 'POST /api/pay/void': closeLink }[route];
  const client = { 'GET /api/pay': () => show(url, env, fetcher), 'POST /api/pay': () => choose(request, env, fetcher) }[route];
  if (!crew && !client) return null;
  if (crew && (!env.LEADS_PULL_KEY || request.headers.get('authorization') !== 'Bearer ' + env.LEADS_PULL_KEY)) return json(401, { ok: false });
  if (!env.STRIPE_KEY) return json(503, { ok: false, error: 'not_configured' });
  return crew ? crew(request, env, fetcher) : client();
}
