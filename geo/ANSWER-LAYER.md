# The answer layer: one client question, one video, one page

The site knows what clients ask and where search engines miss us. The content factory makes videos. This layer joins them, so a video
made for people also answers a question that Google and AI engines can quote.

**The question id is the shared key.** It is the slug of the page in `/answers/`.

    search and AI answers are measured -> questions -> scripts -> videos and pages -> measured again
             ^                                                                         |
             +------------------ the result chooses the next scripts ------------------+

## 1. The site gives questions

`geo/questions.json` in this repository, rewritten by every `python3 src/build.py docs`. It is not published on the site: it says where
searches miss us. For each question: `id`, the wording in four languages,
the facts (`answer`, `steps`, `limits`), `tracked_queries` and `lost_queries`, `priority` (1 searches miss us, 2 not measured, 3 found), `video` with its result (step 5), `page`,
and `link` for the video description, where `{video}` is replaced by the video id.

## 2. The factory marks footage

1. When planning a shoot, it offers questions that fit the job: priority 1 first, without a video first.
2. When sorting footage, it looks for answers: a moment where a question is asked or clear and is answered in words or by hand.
3. Each answer becomes an **answer card**. One long video can carry several cards.
4. A video that answers nothing gets no card. A question is never forced onto a story.
5. A question that has no page goes to the site as a proposal. It becomes a page only if we have our own facts for it; no near-copies.

A good answer: the question in the client's words, the answer in the first sentence, then the proof by hand. Facts come from the feed.
Prices are not spoken, because they change; they stand in the description.

**Written for an agent, watched by a person.** An AI agent quotes a piece, not the whole video, so the answer must make sense alone:
name the thing instead of "it" or "this", say the place and the condition (concrete wall, condo, South Florida), give one checkable
fact (time, tool, limit, guarantee), say what we do not do, and name Double Duty Crew once.

## 3. The factory gives back an answer card

    {"page": "hide-tv-wires-condo",
     "youtube": "11-char id", "start": 0, "seconds": 45, "size": [1080, 1920],
     "date": "2027-01-05", "lang": "en", "consent": "client",
     "title": {"en": "", "ru": "", "uk": "", "es": ""},
     "transcript": {"en": ["paragraph"], "ru": [], "uk": [], "es": []}}

plus a poster in WebP, a frame of the same video. `title` is the video's own short name for the page ("Concrete wall, start to finish"), not the page's question again. The transcript is what was really said, checked by eye, not raw recognition.
In the transcript our prices are menu codes (`$[W1]`).

On YouTube: the title repeats the question, the exact transcript is uploaded as captions, the description has the short answer and `link`,
a long video has a chapter for every card, named as the question.

## 4. The site shows it

The owner approves the video first. Then the card goes into `src/answer_videos.json` under its `page`, the poster into `src/static/av/`,
through a pull request. The page gets the video, the transcript and `VideoObject`; the build refuses an incomplete card.

## 5. The result chooses the next script

| Signal | Where it comes from | What the factory does with it |
|---|---|---|
| `priority`, `lost_queries` | the Monday run (`README.md`) | takes the lost questions first |
| `video.effect`: `up` | the same queries before the video and in two runs after it | uses this opening and shape for neighbouring questions |
| `video.effect`: `same` or `down` | the same | after four weeks makes a new version that differs in one thing |
| `video.effect`: `waiting` | not enough runs yet | does not reshoot and draws no conclusion |
| `video.cited` | an answer of an engine shows our video | keeps the wording of that passage as a model |
| watch time and drop-off | YouTube, on the factory's side | fixes the opening and the length |
| visits and requests | `utm_content` on the site | a video that brings clients weighs more than one that brings views |

The effect is a before/after comparison on few queries, not proof: reviews, the Google profile and page edits move the same numbers.
Before a shoot the question needs at least one tracked query measured once, otherwise its result cannot be seen.
New questions come from client chats and calls as well, without names, addresses or anything that points to a person.

## Another business

The layer is not tied to this site: another business gives the factory its own feed of the same shape in its own profile.
