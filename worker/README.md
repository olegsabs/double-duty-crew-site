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

## Photos from the page

`src/photos.js`. The visitor picks up to 6 photos (`../src/static/photos.js` shrinks them in the browser), they go to
`/api/photos` and the quote form then carries the album. The lead's details start with a link to a plain page with the
photos; the link is long and random, noindex, and opens without a sign-in. Camera data and GPS position are cut out on
the server. Each album is a Durable Object that deletes itself: 14 days without a request, 90 days with one.
Limits: 4 albums an hour per address, 60 a day in total, 900 KB a photo.

A memory wall opens its album with `{"token", "kind": "wall"}`: 16 photos, 40 writes, and `PUT /api/photos/<id>/meta` with
`{"items": [{"slot", "frame", "size": "S|M|L", "x", "y", "zoom", "wide"}]}` (4 KB at most, the whole list each time; `x`, `y` are the crop's center
from 0 to 1, `zoom` from 1 to 10, `wide` is optional: true when the frame hangs on its side). The crew's page prints the crop under each photo. Both kinds are deleted 90 days after the request.

To put the button on a page: `<div data-photos></div>` on a page that has `#qform` and `app.js`. After each change the
page gets a `ddc:photos` event on `document` with `detail.count`.

## Newsletter

`src/news.js`, the letter's words in `src/news-mail.js`. The site's block sends an email to `POST /api/news`; it is saved as `new` and becomes
`in` only after the button behind the link in the confirmation letter. **Letters go to `in` only.** Leaving takes one tap and erases the address.
The person may add a ZIP right after signing up; `near` says whether it is in our three counties. `src` and `utm_*` say where they came from.
Everybody has a share code; `friends` counts those who came by it and confirmed.

- Without the secret `RESEND_KEY` nothing is sent and the site says that the confirmation comes later. Once the key is set (and the domain in
  `NEWS_FROM` is verified at the sender), everybody who waits gets one confirmation letter by themselves, 90 a day at most.
- `GET /api/news/list?after=<next>` with `Authorization: Bearer <LEADS_PULL_KEY>`: totals and the people, 500 at a time, each with their own
  `stop` link for the letter's text and `stop_post` for its `List-Unsubscribe` header (with `List-Unsubscribe-Post: List-Unsubscribe=One-Click`).
- An issue of the newsletter is advertising in the eyes of the law (CAN-SPAM): it needs a postal address and the unsubscribe link in every copy.
- Someone who does not confirm within 30 days of the letter is deleted.

## Puzzle counter

`src/puzzle.js`: `POST /api/puzzle` counts one finished game of a 3D puzzle and answers with "N of 10" once a hundred people have played it.
It keeps three numbers for a puzzle and nothing about the player. A new puzzle gets a line in `PARTS`. The site asks it only when
`"on"` and `"count"` are true in `../src/puzzles.json`.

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
