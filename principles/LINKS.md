# Link principles

A cross-link is the next thought of the reader, written down in the place where it comes up. The machine part (`src/links.py`) finds places and stops mistakes.
The words are written by hand, by these rules.

## The words

1. **Clear when read alone.** People skim: they often see only the link. Cover the paragraph and read the line: who does what, to what? If it can be read in two ways, rewrite it.
   Bad: "A hole in the wall first?" (will they break my wall?). Good: "A hole in that wall? We patch it before the wallpaper: up to 6 inches for `$[R3]`". [1] [2] [3]
2. **Say whose action it is.** "We patch", "we hang", "what to ask your building", "add up your own list".
3. **A link is a promise.** Name what the page really gives and nothing more. Open the page and find the sentence that keeps the promise; if it is not there, change the words or the page. [2]
4. **Give a reason to go.** In this order: a number from our own job ("we planned 4 hours, it took more than 7"), a decision the reader is facing, a price, a question we heard from clients. No teasing: the line says what the page is about, the page tells the rest.
   Too little: "What can go wrong with the TV". Right: "Samsung, LG, Sony: too long a mount screw can damage the TV. What we check".
5. **The first words carry the subject.** The eye catches the beginning of a line, so it starts with the thing or the question, not with "here", "also", "and". [4]
6. **Short, but whole.** Aim at 60-70 characters, 90 is the limit, counted after the price is filled in. Clear beats short. [4]
7. **Different words every time.** Two links to one page say two different things about it; the same words never lead to two pages. The name of the subject stays in the line, for people and for search. [1] [4] [5]
8. **Four languages, written afresh.** Each one sounds like a person who lives in it. Not a translation of the English line.
9. **Never:** "read more", "see also", a bare name of a service, exclamation marks, a typed price (write the menu code), a store or a brand site.

## The place

1. It stands under the sentence that raises the question, not in a list at the bottom. The words around a link count for search too. [1]
2. Two or three on a page, four at most. No study gives a magic number [1]; on a phone the fifth one is noise.
3. Every link has a kind, the question it answers: `proof` (did it really go so?), `price` (what about my case?), `same` (I have that too), `also` (what else in the same visit?),
   `down` (fine, how do I order?). Every answer has exactly one `down`. Service pages and reviews have none: the request form or the price button is right there.
4. Links go both ways: a new page changes the old ones, and two pages may lead to each other when each answers a question of the other.
   One sentence carries one link; if it has one already, take the next sentence that raises the question.
5. When a page is full, the new link replaces the weakest one: fewest clicks, or the loosest tie to its sentence. The page it led to must keep two others.
6. Every answer, guide and review has at least two pages that lead to it. Google asks for one [1]; in a study of 1,800 sites pages with more
   links got more visits from search, which is a correlation and not a proof [5].

## How new links appear

1. **A new page.** The build stops until the page has its own links and two pages that lead to it. It prints the five places on the site whose words are closest to the new page. Closest is not best: choose the place where a reader would really ask, then write the words by the rules above.
2. **Every Monday**, as a step of the weekly run (`geo/README.md`): `python3 src/links.py` shows the pages with the fewest ways in. Three of them get a new link. Then the clicks in Google Analytics: a press reports `link_` and the kind, with the page; which line was pressed is seen from the page opened next. A page read 100 times in a month whose links nobody pressed gets new words or a new place. Under 100 there is nothing to judge yet.
3. **Before every merge** `python3 src/links.py words` prints all lines without the pages around them. Read the new ones as a stranger.

The places a link can take on each kind of page are listed at the top of `src/links.py`.

What the build checks by itself: every target exists in every language, no dead ends and no lonely pages, the number of links, length, empty words, typed prices, the same words for two different pages.
What it cannot check: whether the line is clear and worth pressing. That is rule 1 and rule 4, and a person or a strong model answers for them.

## Sources (read on December 29, 2026)

1. Google Search Central, [Link best practices](https://developers.google.com/search/docs/crawling-indexing/links-crawlable), updated December 10, 2025
2. Nielsen Norman Group, [Better link labels: specific, sincere, substantial, succinct](https://www.nngroup.com/articles/better-link-labels/), 2019
3. W3C, [Link purpose from the link text alone](https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-link-only), WCAG 2.4.9
4. Nielsen Norman Group, [Writing hyperlinks: salient, descriptive, start with the key word](https://www.nngroup.com/articles/writing-links/), 2014
5. Zyppy, [23 million internal links](https://zyppy.com/seo/seo-study/), 2022, updated February 2026
