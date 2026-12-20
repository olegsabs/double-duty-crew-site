# ddc-lead: lead intake Worker

Serves `doubledutycrew.com/api/*` in front of the static site.

- `POST /api/lead`: the site's quote form. Checks the origin, limits (5 an hour per address, 3 a day per phone,
  200 a day in total), the Turnstile token, then saves the lead to KV with the body exactly as it arrived and only
  then answers `ok`. A Telegram notice follows if `TG_BOT_TOKEN` and `TG_CHAT_ID` are set.
- `GET /api/leads?after=<id>`: saved leads, oldest first, for the crew's own machine. Needs `Authorization: Bearer <LEADS_PULL_KEY>`.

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

Secrets never go into the repository.
