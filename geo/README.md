# GEO / AEO / local SEO loop for doubledutycrew.com

Goal: when someone in Bal Harbour, Sunny Isles Beach, Golden Beach, Aventura or Hallandale Beach asks Google, Google Maps, ChatGPT, Perplexity or Gemini for a handyman, TV mounting or furniture assembly (in English, Russian, Ukrainian or Spanish), Double Duty Crew is named, ideally first.

## How AI engines pick a local handyman (what we optimise)

Measured on 2026-12-15 (see `runs/2026-12-15.json`):

- **Maps listings decide.** ChatGPT's local answers are map cards (name, rating, review count, phone, category). Google's local pack is the Google Business Profile. No verified profile + no reviews = invisible, whatever the site says.
- **Listing text is quoted verbatim.** ChatGPT repeated "languages: Russian, Ukrainian" and "$40/hour" from competitors' listings. Our differentiators must be written on every profile in plain words.
- **Directories are the citation layer.** Yelp, Thumbtack, Angi, Nextdoor, Facebook, Craigslist appear in every top-10. Being on them with the same name/phone/area is the cheapest citation.
- **Buyers are told to ask for a COI** (certificate of insurance) for condo towers. Until GL insurance exists we answer honestly and say "ask your building".
- **The site is the source of truth** that engines read for facts: prices, areas, languages, what we don't do. Answer-first pages win "how/how much/can you" questions.

## The six levers

1. **Entity consistency (NAP).** Exactly: `Double Duty Crew` · `(754) 231-0767` · Hallandale Beach, FL, service area Miami-Dade, Broward and Palm Beach counties · https://doubledutycrew.com · category Handyman. Same on GBP, Bing Places, Apple Business Connect, Yelp, Nextdoor (fix Oakland Park), Facebook, Thumbtack, TaskRabbit, Angi. Every profile states: English/Russian/Ukrainian, flat prices per task (visit minimum, TV from $149, prices as in `SERVICES` in `src/build.py`), concrete condo walls, condo towers.
2. **Structured data.** `HomeAndConstructionBusiness` + county `AdministrativeArea`s + `contactPoint.availableLanguage` + `knowsAbout`, `Service` per page, `FAQPage` + `HowTo` on answer pages, `sameAs` to every live profile (fill `SITE[...]_url` in `src/build.py`). `Review`/`AggregateRating` only from real reviews shown on the page.
3. **Answer pages** (`src/geo.py` `ANSWERS`, `/answers/`): one real question per page, direct answer in the first 2 sentences, steps, date. Source of new questions: the queries we lose, client questions from leads, the 32-job KB.
4. **City × service pages** (`/areas/<city>/<service>/`): only pairs people search. Each must carry a real city fact, not a template swap.
5. **Citations and mentions.** Local directories, condo/PM partners (building vendor lists), honest Reddit/forum/Facebook-group answers from Oleg's own account, Russian-speaking community lists. Never fake reviews, never sock puppets.
6. **Review velocity.** Ask every finished client for a Google review (link from `/review/`), then Yelp/Thumbtack. Target: 5 Google reviews by mid-January, then +2/week. Reviews mentioning the city and the job ("TV on concrete in Sunny Isles") count double for AI answers.

Plus technical: `llms.txt`, AI crawlers allowed in `robots.txt`, IndexNow ping on every deploy (`.github/workflows/indexnow.yml`, key file in `src/verify/`) so Bing, and through it ChatGPT search, sees changes within hours.

## Weekly loop (every Monday)

1. **Measure.** Run the queries in `queries.json` through the built-in browser on Oleg's Mac, slowly:
   - ChatGPT logged out: `https://chatgpt.com/?q=<query>&hints=search`, wait ~40 s, read `document.querySelector('main').innerText` (or `p,li,h3` textContent when a login modal covers it). Since 2026-12-21 a logged-out browser gets only 1–2 answers, then a login wall; full coverage needs a logged-in ChatGPT session in the built-in browser. When it is logged in, use a new Temporary Chat for every query and pick «Unpersonalized» before the first message, so memory and custom instructions do not colour the answer. Write the mode into the run file (`chatgpt_mode`: `logged-out` or `temporary-unpersonalized`) and never compare the two modes as one trend.
   - Google: navigate one query at a time, ≥45 s apart (a burst of fetches gets HTTP 429 after ~10). Add `&pws=0`. Record page 1, local pack, AI Overview if shown. Navigate the tab: timers in a background tab stall, and since 2026-12-28 AI Overview is recorded, so compare `google_web` alone with earlier runs. Measure the queries linked to the next videos first.
   - Perplexity / Gemini: only if a logged-in session exists in that browser.
   - Google Search Console, property https://doubledutycrew.com/ (Oleg's Google account, signed in in the built-in browser): Performance (web) totals and top pages, plus the Search generative AI report (AI Overviews and AI Mode), last 7 days. That report opens at `/search-console/performance/search-analytics/ai`. Record impressions, and the top pages and queries in `gsc_ai` of the run file. Also record the regular Web search totals for comparison. Data is thin for a new site; after 2–3 weeks use it to decide which `/answers/` or `/areas/` pages to expand.
   Save `runs/YYYY-MM-DD.json` in the same format and run `python3 geo/score.py geo/runs/<file>`.
2. **Pick the top 3 gaps** (service and city queries first, then language, then conversational).
3. **Ship site fixes** for gaps the site can close: a new answer page, a better first paragraph, a city × service pair, schema, sameAs. One PR, rebuilt `docs/`, rules checked (below).
4. **Push human tasks** into the crew Telegram group, topic «🏗 Бизнес», through the HQ intake on Oleg's Mac: `POST http://127.0.0.1:8420/m/house/task` with `{key, text (RU), owner: oleg|vova|both, due, source: "geo"}`. Keys are stable (`geo:<lever>:<what>`), so re-sending is safe.
5. **Feed the content factory.** A new question worth a video needs a page; link a tracked query to it with `page` in `queries.json`. Go through the `new` entries of `question-proposals.json` too. The build then lists it in `geo/questions.json` (see `ANSWER-LAYER.md`). If an answer cites our video, add `"video_cited": ["engine"]` to the query in the run file, or `"carousel_cited"` for a carousel post. Queries linked to a page with a video or a carousel are measured every week, or its effect stays unknown.
6. **Grow the links between pages** by `principles/LINKS.md`: `python3 src/links.py` prints the pages with the fewest ways in and the closest places for a link. Give three of them a new link, first the pages with
   impressions in Search Console; on a full page it replaces the weakest one. Rewrite the lines of pages read 100+ times in 28 days whose `link_*` events are zero (GA4). Read every new line alone, in all four languages, before the pull request.
7. **Report** to Oleg in one short message: score, delta, what shipped (with the number of new and rewritten links), what needs him.

## Rules (never break)

- No fake or incentivised reviews, no reviews written by us, no sock-puppet posts.
- Never claim licensed, insured, bonded or contractor; never "moving"/"movers" (another company's trademark in class 39).
- No electrical, plumbing, HVAC, roof or permit work offered; jobs under $2,500.
- Spanish pages: never claim we speak Spanish ("hablamos inglés, ruso y ucraniano; puede escribirnos en español"); no "mudanza", "contratista", "con licencia" claims about us.
- Crew number (754) 231-0767 only; never Oleg's personal phone or Gmail.
- No new paid spend (ads, paid listings, tools) without Oleg's explicit OK.
- Prices on pages must match `SITE` in `src/build.py`.
