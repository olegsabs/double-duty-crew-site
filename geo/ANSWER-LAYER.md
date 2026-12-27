# The answer layer: one client question, one video, one page

The site knows what clients ask and where search engines miss us. The content factory makes videos. This layer joins them, so a video
made for people also answers a question that Google and AI engines can quote.

**The question id is the shared key.** It is the slug of the page in `/answers/`.

## 1. The site gives questions

`https://doubledutycrew.com/answers/questions.json`, rebuilt with every build. For each question: `id`, the wording in four languages,
the facts (`answer`, `steps`, `limits`), `lost_queries`, `priority` (1 searches miss us, 2 not measured, 3 found), `has_video`, `page`,
and `link` for the video description, where `{video}` is replaced by the video id.

## 2. The factory marks footage

1. When planning a shoot, it offers questions that fit the job: priority 1 first, without a video first.
2. When sorting footage, it looks for answers: a moment where a question is asked or clear and is answered in words or by hand.
3. Each answer becomes an **answer card**. One long video can carry several cards.
4. A video that answers nothing gets no card. A question is never forced onto a story.
5. A question that has no page goes to the site as a proposal. It becomes a page only if we have our own facts for it; no near-copies.

A good answer: the question in the client's words, the answer in the first sentence, then the proof by hand. Facts come from the feed.
Prices are not spoken, because they change; they stand in the description.

## 3. The factory gives back an answer card

    {"page": "hide-tv-wires-condo",
     "youtube": "11-char id", "start": 0, "seconds": 45, "size": [1080, 1920],
     "date": "2027-01-05", "lang": "en", "consent": "client",
     "title": {"en": "", "ru": "", "uk": "", "es": ""},
     "transcript": {"en": ["paragraph"], "ru": [], "uk": [], "es": []}}

plus a poster in WebP, a frame of the same video. The transcript is what was really said, checked by eye, not raw recognition.
In the transcript our prices are menu codes (`$[W1]`).

On YouTube: the title repeats the question, the exact transcript is uploaded as captions, the description has the short answer and `link`,
a long video has a chapter for every card, named as the question.

## 4. The site shows it

The owner approves the video first. Then the card goes into `src/answer_videos.json` under its `page`, the poster into `src/static/av/`,
through a pull request. The page gets the video, the transcript and `VideoObject`; the build refuses an incomplete card.

## 5. The loop closes

The Monday run (`README.md`) measures the queries again. The result changes `priority` in the feed, and visits and requests by
`utm_content` show which video brought clients.

## Another business

The layer is not tied to this site: another business gives the factory its own feed of the same shape in its own profile.
