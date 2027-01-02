# Double Duty Crew — doubledutycrew.com

Static site, English + Russian. Edit `src/build.py` (one `SITE` config at the top: phone, profile links, `insured` flag), then rebuild:

```bash
python3 src/build.py docs
```

`docs/` is served by GitHub Pages with the custom domain in `docs/CNAME`.

## Prices

One source: the crew's price menu in HQ (`ops/phone/price-menu.md`). `ops/prices.py publish` there writes `src/prices.json` here,
redraws the share image, rebuilds `docs/` and opens the pull request. Never edit `prices.json` by hand and never type a price into a
text: write the menu code, `$[W1]` (see `src/prices.py`). The build stops on a typed price; `python3 src/test_prices.py` moves every
price and checks that all pages follow, in all four languages.

Rules: no "moving"/"movers" wording (trademark), never claim "licensed"/"contractor", no electrical or plumbing services, no fake reviews.

## Search titles and descriptions (`src/search_text.json`)

Every page takes its browser title and search description from its own code; in `/answers/` and `/tv/` that is the question and the start of the lead, cut by `brief()` at the end of a sentence. When that is too long or says too little, give the page its own text in `src/search_text.json`: the English path of the page (`/` for the home page), then the language, then `title` (up to 60 characters, optional) and `desc` (up to 155 with the prices filled in, prices as menu codes, optional). `head()` reads the file for every page and the home page reads it in `home_v2()`, so any page can have an entry. The home page's `title` is used whole, without the brand added after it. The heading on the page does not change. A city page needs an entry under its own path; without one, the first sentence of its template lead is the description, so keep that sentence between 70 and 155 characters.

## Outside sources on answers (`"sources"` in `src/geo*.py`)

An answer in `/answers/` or `/tv/` that states a maker's figure, a law or an agency's advice lists where it comes from: `"sources": [("Name", "https://...")]` next to its `slug`. The page shows them as one line under the note. Only the maker's own support page, the law or the agency: no store page for the goods, no blog. Open the source before you add it.

## Answer videos (`src/answer_videos.json`)

A short video can sit on a page of `/answers/`, between the direct answer and the steps. A page without an entry is built as before.
To add one, put the poster (the video's own frame, WebP) at `src/static/av/<code>-<page slug>.webp` and a card at the end of the list under the page's slug.
The page shows the last card; earlier versions stay, so their results are not lost.


- `code`: the factory's 6-character code of the video, the same as in `utm_content`; `youtube`: the 11-character id; `date`: publishing day; `seconds`: length of the whole video; `size`: `[width, height]`; `lang`: the spoken language (`en`, `uk`, `ru`);
- one long video may answer several pages: the same `code` on each page with the same `youtube`, `date`, `seconds`, `size`, `lang` and `consent`, and its own `start`, `end`, poster, title and transcript;
- `consent`: `client` (the client agreed to show the home) or `own` (no client's home in the frame); `start` and `end` (optional): the seconds of the answer inside a longer video;
- `title` and `transcript` (a list of paragraphs) in all four languages, prices as menu codes; `machine`: the languages whose text no person has
  checked, the page marks them as machine translation (never the spoken language). The title is the video's own
  short name, like "Concrete wall, start to finish": the page's question already stands above it.

The build stops if anything is missing. YouTube is contacted only after the visitor presses play, and `/privacy/` gains a line about it.
Film a client's home only with the client's consent. If it is taken back, see "Consent taken back" in `geo/ANSWER-LAYER.md`. `python3 src/test_answer_videos.py` checks both states.
How the content factory and the site work together: `geo/ANSWER-LAYER.md`.

## Answer carousels (`src/answer_carousels.json`)

A carousel of 3 to 10 pictures can sit on the same page, after the video if there is one. The rules are those of the videos: the last card shows,
earlier versions stay, a page without an entry is built as before, and the build stops if anything is missing.

- pictures: `src/static/ac/<code>/<lang>-<number>.webp`, 300 KB at most each; `langs`: the languages they are made in, the original first. A page in another language shows
  the first one and says so;
- `code`, `date`, `size`, `title`, `consent`, `machine`: as for a video; a video and a carousel of one question never share a day;
- `slides`: the words of each slide in all four languages. They stand under the picture as text. No prices or discounts: a picture cannot follow the menu;
- `generated`: the numbers of slides whose picture is generated, `[]` if none. The page says that these are not photos of our work.

`python3 src/test_answer_carousels.py` checks both states.

## Paths served by other Workers

`doubledutycrew.com/lens*` belongs to the Worker `hq-lens` in the private HQ repository (its spec 103),
not to this site. Do not create pages under `/lens/`; the site only keeps it out of search
(`robots.txt` in `src/build.py`).

## Free tools (`src/tools.py`, `src/tools.json`)

`/tools/<slug>/`: a page that counts something for the visitor, in four languages. People far from Florida use it too, so the request form at the end
says where we work. The first one, the picture hanging calculator, gives the height of the nails and the spot of each. Python counts the first result
(`hang()`), `src/static/tools-hang.js` counts the same way after every change of a field; change both together. A habit of galleries or decorators is named
as theirs. Tools are in the sitemap and in `llms.txt`; at least two pages lead to each (`src/links.json`).

## Furniture reviews (`src/furniture_reviews.py`, `src/furniture_reviews.json`)

`/furniture-reviews/<slug>/`: a review of one piece by the people who built it, in four languages. The rules stand at the top of the module:
only what we assembled ourselves, our own photos (`src/static/furniture-reviews/`), no client name, a dated store price, a plain answer to "who paid".
Stores and brands are named in words, never linked. After the verdict come three next steps (still choosing, already bought, stuck), and the form below already knows the piece and our price.
`hours` are the three bars: our guess, what it took, our estimate for the next one. `work` is our price as a menu code (`5*A4s`).

## The partners' money page (`src/static/money.html`, `src/static/money-v2.html`)

`/money/` shows a snapshot that the crew's own machine seals; the key is only in the link (`worker/src/money.js`). `/money/v2/` is its new look: the same link
and snapshot, and it says "not turned on yet" until the snapshot has the part it draws (`live`). Both stay out of search. Never put a real figure or client into either file.

## Request form

`src/ask_form.py` writes the form of every inner page and lends its parts to the home page; `src/static/ask.css` and `ask.js` are its look and behaviour, `app.js` (home page: `v2.js`) sends it and keeps the draft. The ad pages in `/lp/` have a form of their own.

- `form(b, t, service=...)` asks what exactly (`SOME`), with no service it first asks what kind of work (`FIRST`), and with `about={...}` it shows one named thing and asks nothing.
- `topic=<slug>`: a guide about one job (`TOPIC`) opens with that job chosen, its neighbours beside it and the price the guide names. A new guide about one job gets a line there; a general one asks as before.
- Prices on the tiles are menu codes (`COST`). The line under the button names the visit minimum of the page's own service (`visit_min()` in `build.py`).
- The draft keeps the visitor's words apart by page (`notes`), the tapped tiles by service, or by guide where the guide has its own set (`items`).
- Pictures: `src/static/pick/`, our own 3D, see `src/ask_3d/`.

## Guides (`src/guides.py`, `src/guides.json`)

`/guides/<slug>/`: a story from one of our own jobs that gives the reader a result, in four languages. The rules stand at the top of the module. Photos: `src/static/guides/`,
two widths each, no faces and nothing that tells the home apart. The share picture: `python3 src/og/draw_reviews.py SLUG PICTURE`. The roll counter counts alike in `guides.py` and
`static/guides-rolls.js`. An interactive scene goes into `SCENES` and stands right after the trick.
The wallpaper guide has one: the leaf wall, `src/leaf_wall.py`, files in `src/static/leaf-wall/`, how it is drawn, baked and built in `src/leaf_wall_3d/README.md`.

## Newsletter (`src/newsletter.py`, `src/newsletter.json`)

`/newsletter/` and the block at the end of every guide and furniture review: one field, the email. Then an optional ZIP and a link for friends (`/newsletter/?r=<code>`).
The list, the confirmation letter and the sender's switch: `worker/README.md`, "Newsletter". `/newsletter/letter/` is where the buttons of our letters lead; it loads no analytics.
`?source=<name>` in a link (a QR on a paper card, for example) says where the person came from. The rules stand at the top of the module.
`"newsletter": False` in `SITE` takes it off the whole site. Deploy the Worker before the pages: a form without its Worker only shows an error.

## 3D puzzles (`src/puzzles.py`, `src/puzzles.json`)

A hub and four games in four languages: what holds the TV in three walls, the hours it took to build a wardrobe, five mistakes in a room, frames over a sofa.
Play first, the result at once; an email (the newsletter's own form, source `puzzle_<id>`) opens the breakdown, a South Florida ZIP opens the prices.
The game is `src/static/pz.js`, the pictures are in `src/static/puzzles/`, how they are rendered: `src/puzzles_3d/README.md`.

`"on": false` keeps them at the unlisted `/demo/...` address: noindex, no analytics, a form that cannot send; the build stops if it could. To open them:

1. The owner has played all four and said yes.
2. Set `"on": true`: the pages move to `/puzzles/`, enter the sitemap and get the live form.
3. The counter "N of 10 people": deploy the Worker first (`worker/README.md`, "Puzzle counter"), then set `"count": true`. The number appears after a hundred real games.

Answers come only from pages of this site and from our own timings; a new puzzle that needs another fact gets the page with that fact first.

## Room of the week (`src/room_week.py`, `src/room_week.json`)

One 3D room after a move, $500 of play money and the crew's own menu: every tap changes the room, the money does not cover everything, some jobs wait for others.
At the end: before and after, the sum, a link for a friend (their picks travel after `#`, both rooms stand side by side), the same set as a ready request for a South Florida ZIP, one email field.
The game is `src/static/rw.js`, the layers are in `src/static/room-week/`, how they are rendered: `src/room_week_3d/README.md`. Prices are menu codes in `JOBS`.

`"on": false` keeps it at the unlisted `/demo/...` address: noindex, no analytics, nothing can be sent; the build stops if it could.
To open it: the owner has played it and said yes, then `"on": true`; the page moves to `/room-of-the-week/` and gets the live form and the real request.
"What players picked" is not built: it needs its own counter in the Worker and may show a number only after a hundred real games.

## Links between pages (`src/links.py`, `src/links.json`)

Rules for the words and the places: `principles/LINKS.md`. A new answer, guide or review goes out only with its own links and with two pages that lead to it; otherwise the build stops and prints the places
where a link fits. `python3 src/links.py` shows the pages with the fewest ways in, `python3 src/links.py words` prints every line alone, `python3 src/test_links.py` checks the guard itself.

## Memory wall (`src/memory_wall.py`, `src/memory_wall.json`)

A page of its own: 3, 5, 10 or 15 of the visitor's photos printed, framed and hung for one price. It is closed until the LLC exists.

- `"on": false` (now): an unlisted preview address, noindex, no ad tags, a form that cannot send. The build fails if the closed page could send a request.
- `"on": true`: the page moves to `/lp/memory-wall/` with the ad tags and the live form.

While the visitor tries things, the photos stay on the phone. Each one is cropped to the print of its frame (8x10, 11x14, 16x20): around the faces if there are any, and the visitor can move and zoom it by hand. The faces are found in the browser by `@vladmandic/face-api` 1.7.15 (MIT, its tiny face detector), kept in `src/static/mw/face/` and fetched only after photos are picked. A photo under 100 dots per inch of print gets a mark. On the open page the photos travel with the request: when the visitor starts filling in the form, `mw.js` sends a copy of each photo on the wall (1600 px at most) to a wall album of `/api/photos` (16 places) and one list of crops to `/api/photos/<id>/meta` (frame number, print size, whether the frame hangs on its side, the middle of what shows, zoom), and sets `window.ddcPhotos` so that `app.js` attaches the album to the request. The crew's album page prints the crop under each photo. The album is deleted 90 days after the request. Print-size originals are not sent from the page: we ask for them afterwards. The closed page has no form that can be filled in, so it sends nothing.

"See it on your own wall": the visitor picks a photo of their wall and it takes the place of the sample room. It is only shown in the browser and is never sent, not even with the request. The slider sets the size of the frames (nobody knows how wide that wall is), dragging any frame moves the whole group, "Sample room" brings the stock room back. The wall color is not drawn on the visitor's own wall.

Before `"on": true`: the LLC and its bank account, the accountant's answer on sales tax and the registration for it, one test order from the printer, a private upload link for client photos with deletion after 30 days, Oleg's yes to the prices. After it: one test request from the live page, then the ads go to review, then Oleg's yes to the date and the cap.

## Photo wall (`src/photo_wall.py`, `src/photo_wall.json`)

A page of its own, a sister of the memory wall: one photo of the visitor printed as wallpaper for a whole wall and hung. Closed the same way: `"on": false` is an unlisted
preview with a form that cannot send, `"on": true` moves the page to `/lp/photo-wall/`.

- the price is `base + sqft * area` with a smallest area, counted in `photo_wall.py` and `fw.js` alike; a bumpy wall adds "smoothing", priced from a photo;
- the picture and the photo of the visitor's own wall stay in the browser. Four corners set the wall, the photo is divided by the wall's own color so the print shows in true color, and a brush brings furniture forward;
- the photo is judged by its dots per inch on the chosen wall: `dpi.sharp` and up is printed as it is, down to `dpi.low` it is enlarged first, below that we ask for the original. Both limits are a starting guess until the first test print;
- sample pictures in `src/static/fw/`: Pexels 2387873, 1174732, 189349, 417074. The room is the memory wall's.

Before `"on": true`: everything on the memory wall's list, three practice walls, a sample of both wallpapers left up for a month, the printer's real shipping price and the height of its strips
(the one we looked at sells strips up to 8 ft, the page goes to 10), and a way for the photo to travel with the request: today this page never sends it.

## Pull-out shelves (`src/pullout_shelves.py`, `src/pullout_shelves.json`)

A page of its own: pull-out shelves for the kitchen cabinets the visitor already has. They tap a cabinet, it opens, they choose the shelves and see the price.
Closed like the memory wall: `"on": false` is an unlisted preview with a form that cannot send, `"on": true` moves the page to `/lp/pull-out-shelves/`.

- the price is `base + shelf * number of shelves`, the same for every width, with a smallest job of `min` shelves; above `max` the page promises one price after measuring. `pullout_shelves.py` and `ks.js` count alike;
- the kitchen is our own 3D render cut into slices, one per cabinet, all to one scale (14 pixels per inch, 106 inches high), so any slices can stand side by side. Files in `src/static/ks/`: a letter for the cabinet (`n` narrow, `s` standard, `w` wide, `p` pantry, `r` range) and its state: `0` closed, `b` as it is today, a number for the shelves pulled out;
- the scene is `tools/ks_kitchen.py` (Blender as a Python module), `tools/ks_cut.py` cuts it. A changed picture gets a new name, the edge keeps old files under old names.

Before `"on": true`: everything on the memory wall's list except the photo upload, two shelves installed in our own kitchen with the time written down, the maker's price and delivery time checked again, Oleg's yes to the prices.

## Condo watch (`src/condo_watch.py`, `src/condo_watch.json`)

A page of its own: water and humidity sensors, visits on a schedule and one owner page for a condo that stands empty. The visitor causes a leak on the floor plan, builds a plan and sees the price.
Closed like the memory wall: `"on": false` is an unlisted preview with a form that cannot send, `"on": true` moves the page to `/lp/condo-watch/`.

- a month costs the plan (`month`, `two`, `week`) + `room` for a third bedroom + `plants` - `neighbor` for each neighbor in the building; the kit, closing and opening are paid once. `cw.js` counts it, `condo_watch.py` writes the first state;
- the floor plan is our own drawing, `src/condo_watch_plan.svg`; the owner page on it is a marked sample;
- no door, motion or smoke sensors: that may be alarm work, which needs a license. Door codes and key places are never asked for on the page.

Before `"on": true`: the LLC and insurance that covers a client's property in our care, an agreement checked by a lawyer (liability, renewal, canceling, keys), the kit tested in one home, a working owner page with alerts, an answer on sales tax.

## Seasons (`src/seasons.py`, `src/seasons.json`)

The memory wall opened by a silent film: a finished wall in a 3D living room, one print comes alive, four family moments, back to the wall, in a loop. The film, a line and the order of the stories follow the calendar in Florida.
For now this is a closed, unlisted sample at `/demo/wall-seasons-r7k2vq9tx4/`. The memory wall page itself does not change.

- `"on": false` in `seasons.json`: no calendar, the page always shows the neutral `base` line.
- `"orders_on": true`: shows the "order by" dates (`lead_days` before the holiday). Turn on only when sales start and the lead time is proven.
- The first season whose dates match wins; no match shows `base`. Dates are the visitor's New York date, no rebuild needed.
- Look at any season: `?season=<id>` or `?season=base`.
- Films: `src/static/seasons/<film>-{wide,tall}.{mp4,webp}`; each season names its `film`, several can share one. One size of one film loads, after the page; with reduced motion, a data saver or refused autoplay the first frame stays with a Play button. A changed film gets a new name, the edge keeps old files under old names.
- Footage: free Pexels videos, ids in `film.clips`. The page says the room is 3D and the people are stock models. Never call these people our clients.
- Check the calendar: `node src/test_seasons.js`.
