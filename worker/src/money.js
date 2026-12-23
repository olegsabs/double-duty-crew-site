// The crew's live money page, /money/#<id>.<key>.
// PUT /api/money        the crew's own machine sends one sealed snapshot (Bearer LEADS_PULL_KEY).
// GET /api/money?id=…   the page reads it. The answer is AES-256-GCM ciphertext: the key is only in
//                       the link's fragment, so this server and anyone without the link see noise.
const ID = /^[A-Za-z0-9_-]{16,40}$/;
const BOX = /^[A-Za-z0-9_-]{40,}$/;
const MAX = 1_000_000;

const reply = (status, body) => new Response(JSON.stringify(body), {
  status,
  headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
});

export async function handleMoney(request, env) {
  const url = new URL(request.url);
  if (url.pathname !== '/api/money') return null;
  if (request.method === 'GET') {
    const id = url.searchParams.get('id') || '';
    const box = ID.test(id) ? await env.LEADS.get('fin:' + id) : null;
    return box ? reply(200, { ok: true, box }) : reply(404, { ok: false });
  }
  if (request.method !== 'PUT') return reply(405, { ok: false });
  const key = env.LEADS_PULL_KEY;
  if (!key || request.headers.get('authorization') !== 'Bearer ' + key) return reply(401, { ok: false });
  const text = await request.text();
  if (text.length > MAX) return reply(413, { ok: false });
  let body;
  try { body = JSON.parse(text); } catch (e) { return reply(400, { ok: false }); }
  if (!body || !ID.test(body.id) || !BOX.test(body.box)) return reply(400, { ok: false });
  await env.LEADS.put('fin:' + body.id, body.box);
  return reply(200, { ok: true });
}
