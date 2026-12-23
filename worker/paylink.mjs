// Pay links with a tip, from the crew's Mac. See README.md.
import { execFileSync } from 'node:child_process';

const usd = (c) => '$' + (c / 100).toFixed(2);
const [cmd, ...rest] = process.argv.slice(2);
const args = [];
const opt = {};
for (let i = 0; i < rest.length; i++) {
  if (rest[i].startsWith('--')) opt[rest[i].slice(2)] = rest[++i];
  else args.push(rest[i]);
}

async function call(method, path, body) {
  const key = execFileSync('security', ['find-generic-password', '-s', 'sabsai-hq', '-a', 'ddc_leads_pull_key', '-w']).toString().trim();
  const r = await fetch('https://doubledutycrew.com/api/pay/' + path, {
    method, headers: { authorization: 'Bearer ' + key }, body: body && JSON.stringify(body),
  });
  const out = await r.json();
  if (!out.ok) throw new Error(`${r.status} ${out.error || ''}`);
  return out;
}

try {
  if (cmd === 'new' && args.length === 2 && /^\d+(\.\d{1,2})?$/.test(args[0])) {
    const out = await call('POST', 'new', { amount: Math.round(Number(args[0]) * 100), title: args[1], name: opt.name, lang: opt.lang, ref: opt.ref });
    console.log(out.url);
  } else if (cmd === 'list') {
    for (const l of (await call('GET', 'list')).links) {
      const state = l.paid ? `PAID work ${usd(l.amount)} + tip ${usd(l.paid.tip)}` : l.void ? 'closed' : 'waiting';
      console.log([l.at.slice(0, 16), l.id, l.name || '-', l.title, usd(l.amount), state].join('  '));
    }
  } else if (cmd === 'void' && args.length === 1) {
    const out = await call('POST', 'void', { id: args[0] });
    console.log(out.paid ? 'already PAID ' + usd(out.paid.total) : 'closed');
  } else {
    console.error('usage: paylink.mjs new <dollars> "<work>" [--name N] [--lang en|es|ru|uk] [--ref R] | list | void <id>');
    process.exitCode = 2;
  }
} catch (e) {
  console.error(String(e.message || e));
  process.exitCode = 1;
}
