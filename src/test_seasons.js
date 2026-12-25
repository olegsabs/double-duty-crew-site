// node src/test_seasons.js : every day of 2027 to 2036 has its season, holidays land where they should, and no "order by" date is a lie.
const fs = require('fs'), path = require('path'), assert = require('assert');
const { pick, orderBy, utc } = require('./static/season-pick.js');
const raw = JSON.parse(fs.readFileSync(path.join(__dirname, 'seasons.json'), 'utf8'));
const cfg = { on: true, orders: true, days: raw.lead_days, base: { id: 'base' }, seasons: raw.seasons };
const seen = new Set();
for (let t = utc(2027, 1, 1); t <= utc(2036, 12, 31); t += 864e5) {
  const s = pick(cfg, t), by = orderBy(cfg, s, t);
  assert(s.id !== 'base', 'no season on ' + new Date(t).toISOString());
  if (by !== null) assert(by >= t, 'a date that has passed on ' + new Date(t).toISOString());
  seen.add(s.id);
}
assert.strictEqual(seen.size, raw.seasons.length, 'a season that never shows');
const on = (y, m, d) => pick(cfg, utc(y, m, d)).id, day = (y, m, d) => { const t = utc(y, m, d), b = orderBy(cfg, pick(cfg, t), t); return b && new Date(b).toISOString().slice(0, 10); };
assert.strictEqual(on(2026, 12, 25), 'house_is_full');
assert.strictEqual(on(2026, 12, 26), 'year_on_your_phone');
assert.strictEqual(on(2027, 1, 10), 'year_on_your_phone');
assert.strictEqual(on(2027, 2, 14), 'two_people_one_wall');
assert.strictEqual(on(2027, 5, 9), 'behind_the_camera');
assert.strictEqual(on(2027, 5, 10), 'never_poses');
assert.strictEqual(on(2027, 6, 20), 'never_poses');
assert.strictEqual(on(2027, 6, 21), 'too_hot_to_go_out');
assert.strictEqual(on(2027, 11, 25), 'before_everybody_lands');
assert.strictEqual(on(2027, 11, 26), 'house_is_full');
assert.strictEqual(day(2027, 1, 20), '2027-01-24');
assert.strictEqual(day(2027, 1, 25), null);
assert.strictEqual(day(2027, 4, 1), '2027-04-18');
assert.strictEqual(day(2027, 11, 28), '2027-12-03');
assert.strictEqual(pick(Object.assign({}, cfg, { on: false }), utc(2027, 5, 9)).id, 'base');
assert.strictEqual(orderBy(Object.assign({}, cfg, { orders: false }), pick(cfg, utc(2027, 4, 1)), utc(2027, 4, 1)), null);
console.log('seasons: ok,', seen.size, 'seasons, 10 years');
