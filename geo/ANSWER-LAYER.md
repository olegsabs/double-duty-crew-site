# The answer layer: one client question, one page, a video and a carousel

The site knows what clients ask and where search engines miss us. The content factory makes videos and carousels. This layer joins them, so what is
made for people also answers a question that Google and AI engines can quote. Steps 1 to 5 are the same for both formats; what differs for a carousel is in "Carousels".

**The question id is the shared key.** It is the slug of the page in `/answers/`.

    search and AI answers are measured -> questions -> scripts -> posts and pages -> measured again
             ^                                                                        |
             +------------------ the result chooses the next scripts -----------------+

## 1. The site gives questions

`geo/questions.json` in this repository, rewritten by every `python3 src/build.py docs`. It is not published on the site: it says where
searches miss us. For each question: `id`, the wording in four languages,
the facts (`answer`, `steps`, `limits`, and `spoken_facts`: the same facts without prices, for the camera), `tracked_queries` and `lost_queries`, `priority` (1 searches miss us, 2 not measured, 3 found), `videos` and `carousels`: every version with its result (step 5), `page`,
`carousel_link` for a carousel post (`{platform}` is `instagram`, `facebook` and so on), and `link` for the video description, where `{code}` is replaced by the factory's own
6-character code of the video on that platform. The code is known before the upload; the card ties it to the YouTube id.

## 2. The factory marks footage

1. When planning a shoot, it offers questions that fit the job: priority 1 first, without a video first.
2. When sorting footage, it looks for answers: a moment where a question is asked or clear and is answered in words or by hand.
3. Each answer becomes an **answer card**. One long video can carry several cards.
4. A video that answers nothing gets no card. A question is never forced onto a story.
5. A question that has no page goes into `geo/question-proposals.json`: `question`, `lang`, `source` (`footage`, `comments`, `clients`),
   `date`, `codes` of the videos that answer it, `status` (`new`, `page`, `declined` with a `reason`). The Monday run reviews the new ones. No names, addresses
   or phone numbers: the repository is public. A question becomes a page only if we have our own facts for it; no near-copies.

A good answer: the question in the client's words, the answer in the first sentence, then the proof by hand. Facts come from `spoken_facts`.
Prices are not spoken, because they change; they stand in the description.

**Written for an agent, watched by a person.** An AI agent quotes a piece, not the whole video, so the answer must make sense alone:
name the thing instead of "it" or "this", say the place and the condition (concrete wall, condo, South Florida), give one checkable
fact (time, tool, limit, guarantee), say what we do not do, and name Double Duty Crew once.

## 3. The factory gives back an answer card

    {"page": "hide-tv-wires-condo",
     "code": "a1B2c3", "youtube": "11-char id", "seconds": 45, "size": [1080, 1920],
     "date": "2027-01-05", "lang": "en", "consent": "client",
     "title": {"en": "", "ru": "", "uk": "", "es": ""},
     "transcript": {"en": ["paragraph"], "ru": [], "uk": [], "es": []}}

`seconds` is the length of the whole video; an answer inside a longer one adds `start` and `end`. With the card comes a poster in WebP, a frame of that answer, named `<code>-<page>.webp`.
One video that answers several questions gives one card per page: `code`, `youtube`, `date`, `seconds`, `size`, `lang` and `consent` are the same, `start`, `end`, title, transcript and poster are each page's own.
On one page a code stands once. `title` is the video's own short name for the page ("Concrete wall, start to finish"), not the page's question again. The transcript is what was really said: a person
checks the spoken language by eye. Translations no person has checked are listed in `"machine": ["uk", "es"]`, and the page says "Machine translation" above them.
In the transcript our prices are menu codes (`$[W1]`).

On YouTube: the title repeats the question, the exact transcript is uploaded as captions, the description has the short answer and `link`,
a long video has a chapter for every card, named as the question.

## 4. The site shows it

The team votes in the factory, and publishing still needs the owner's separate yes. Then the card is added to the end of the list under its `page`
in `src/answer_videos.json`, the poster into `src/static/av/`,
through a pull request. The page gets the video, the transcript and `VideoObject`; the build refuses an incomplete card.
A new version is a new card after the old one: the page shows the last, and the results of both stay.

### Consent taken back

A client may change their mind at any time and gives no reason. Taking a video down needs nobody's approval.

1. **At once:** the factory makes the video private on YouTube. The player on our page stops showing it the same minute, before any change to the site.
2. **The same day:** the site gets the message with the `code`. The card is cut to `{"code": "", "date": "", "withdrawn": "YYYY-MM-DD"}`, so the
   YouTube id, titles and transcripts are gone, the poster file is deleted, and the pull request is merged without waiting. GitHub Pages publishes it in minutes.
   If the code stands on several pages, all its cards are cut and all its posters `<code>-*.webp` deleted at once: the build refuses a half.
   The build refuses a withdrawn card that keeps anything else. The page goes back to text; an earlier version is not shown in its place.
3. **After:** the factory removes the footage from its own videos and archive, and checks the page and the poster's address.

The history of this public repository keeps deleted files. So a poster of a client's home is a close-up of the work (hands, tool, wall),
never a view of the room, and the transcript names no person, building or address.

## 5. The result chooses the next script

| Signal | Where it comes from | What the factory does with it |
|---|---|---|
| `priority`, `lost_queries` | the Monday run (`README.md`) | takes the lost questions first |
| `videos[].effect`: `up` | the same queries before the video and in two runs after it | uses this opening and shape for neighbouring questions |
| `videos[].effect`: `same` or `down` | the same | after four weeks makes a new version that differs in one thing |
| `videos[].effect`: `waiting` | not enough runs yet | does not reshoot and draws no conclusion |
| `videos[].cited` | an answer of an engine shows our video | keeps the wording of that passage as a model |
| watch time and drop-off | YouTube, on the factory's side | fixes the opening and the length |
| visits and requests | `utm_content` on the site | a post that brings clients weighs more than one that brings views |

The effect is a before/after comparison on few queries, not proof: reviews, the Google profile and page edits move the same numbers.
Before a shoot the question needs at least one tracked query measured once, otherwise its result cannot be seen.
New questions come from client chats and calls as well, without names, addresses or anything that points to a person.

The two formats of one question share its queries. So the result of a card is counted until the next card of either format comes out,
and the build refuses a video and a carousel of one question on the same day. Leave at least two Monday runs between them, or the first one stays `waiting`.

## Carousels

A carousel goes through every stage a video does: question, script, voice, production, vote, the owner's yes, page, measurement. It needs no shoot, so it is the quick way
to answer a question of priority 1 that has no footage yet.

**Script.** One slide, one thought, short enough to read without zooming:

1. the client's question in the client's words;
2. the direct answer, complete without the other slides;
3. the proof or the steps, one per slide, from `spoken_facts` only;
4. last: the limit or condition, what we do not do, Double Duty Crew once, what to press.

**Voice.** `principles/PRODUCT.md` decides: a child must understand it, only true things, no status we do not have (licensed, contractor, movers, insured), no electrical or
plumbing work. Look: `principles/DESIGN.md`. A script that breaks one of these does not reach the vote.

**Pictures.** Our own photos of the job come first. A generated picture may explain (a scheme, a wall in section) but never plays our work, and its number goes into `generated`.
No prices or discounts on a slide: a picture cannot follow the menu. Consent works as for a video.

**Card.** Added to the end of the list under `page` in `src/answer_carousels.json`:

    {"page": "hide-tv-wires-condo",
     "code": "c1B2c3", "date": "2027-01-05", "consent": "own",
     "langs": ["en", "ru"], "size": [1080, 1350], "generated": [],
     "title": {"en": "", "ru": "", "uk": "", "es": ""},
     "slides": [{"en": "", "ru": "", "uk": "", "es": ""}]}

`slides` holds the exact words of each slide, 3 to 10 of them. With the card come the pictures, WebP up to 300 KB: `src/static/ac/<code>/<lang>-<number>.webp` for every language in `langs`, the original first.
A person checks the original; unchecked translations are listed in `machine`.

**Written for an agent.** Text inside a picture is not a reliable source for a search engine or an agent. So the page repeats the words of every slide as text, and in the post the first
line of the caption is the question, the second is the whole answer, and every picture has alt text. The account must be a public professional one:
only those are open to Google.

**Result.** The same table as in step 5, with `carousels[].effect` and `carousels[].cited`. Saves and shares take the place of watch time and stay on the factory's side.

**Consent taken back.** The same rule and the same day: the factory deletes the post on every platform, the card is cut to `code`, `date`, `withdrawn`, and the folder
`src/static/ac/<code>/` is deleted. The build refuses a withdrawn card whose pictures are still there.

## Another business

The layer is not tied to this site: another business gives the factory its own feed of the same shape in its own profile.
