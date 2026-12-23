# ddc-lead: lead intake Worker

Serves `doubledutycrew.com/api/*` in front of the static site.

- `POST /api/lead`: the site's quote form. Checks the origin, limits (5 an hour per address, 3 a day per phone,
  200 a day in total), the Turnstile token, then saves the lead to KV with the body exactly as it arrived and only
  then answers `ok`. A Telegram notice follows if `TG_BOT_TOKEN` and `TG_CHAT_ID` are set.
- `GET /api/leads?after=<id>`: saved leads, oldest first, for the crew's own machine. Needs `Authorization: Bearer <LEADS_PULL_KEY>`.

- Ad attribution: the form sends the ad click ids and utm tags it saw on arrival (`gclid`, `gbraid`, `wbraid`, `fbclid`,
  `utm_*`, kept 90 days in the visitor's browser). They are saved with the lead under `lead.attr`, so the crew's
  machine can later report booked jobs back to Google Ads and Meta.
- Meta Conversions API: with `META_PIXEL_ID` and `META_CAPI_TOKEN` set, every saved lead is also sent to Meta as a
  `Lead`, phone hashed with SHA-256, `event_id` = lead id (the browser Pixel uses the same id, so Meta counts one).
  Best effort after the save; a failed call never loses or delays the lead.

If the Worker answers anything but `ok`, the form falls back to the ready text message, so a request is never lost.

The form uses the Worker only when `SITE["turnstile_sitekey"]` in `src/build.py` is set. Empty key = the old
text-message form.

```bash
cd worker
npm test                                   # node --test, no dependencies
npx wrangler kv namespace create LEADS     # once; put the id into wrangler.toml
npx wrangler secret put TURNSTILE_SECRET   # and LEADS_PULL_KEY, optionally TG_BOT_TOKEN, TG_CHAT_ID
npx wrangler deploy
```

## Card payment with a tip

`doubledutycrew.com/pay/#<id>` shows the price and asks for a tip: 10, 20 or 30 percent in dollars, an own amount, or
no tip. Nothing is chosen in advance. The client then pays on Stripe Checkout, where the tip is its own line. The price
is kept in KV; the browser can only send the tip choice. Code: `src/pay.js`, page: `../src/static/pay.html`.

On the crew's Mac (the key comes from the Keychain):

```bash
node paylink.mjs new 129 "Motorized shade setup" --name Susan --lang en   # prints the link for the client
node paylink.mjs list                                                    # paid or not, the tip on its own
node paylink.mjs void <id>                                               # the client paid another way
```

Needs the secret `STRIPE_KEY`: a restricted key with one permission, Checkout Sessions: Write. Without it the pay
endpoints answer 503 and the rest of the Worker is unaffected.

Secrets never go into the repository.
