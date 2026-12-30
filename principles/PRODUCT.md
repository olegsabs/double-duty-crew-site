# Product principles

1. **The site exists to bring requests.** Requests and page speed beat looks. A change that lowers either is rolled back.
2. **A child must understand it.** Short names, pictures, one thought per screen. No tables and no textbook tone on ad pages.
3. **The price is on the page.** Prices come only from the menu codes (`$[W1]`), never typed. Assembly is "from" until we see the photo of the box label. A repair with something hidden gets a price range first and a firm price on site before we start; if the client declines, only the visit minimum is due. A price above $300 is never the first number a visitor meets: it stands in a ladder with every step priced on the page, and we recommend the smallest visit the list fits. The $300 line is temporary: review it after 30 new quotes.
4. **What the visitor picked travels with the request.** The request form asks its questions with pictures, one at a time, and needs only a phone number; photos are added in the form itself, everything else is folded and the crew asks it in the conversation. What is folded but filled in is written on the fold. A page about one thing puts that thing on a card, and words typed on one page never travel with the request of another. Nobody types the same thing twice, and a request is never lost: if the server fails, the form offers a ready text message.
5. **Only true things.** No invented reviews, numbers or jobs. Stock and generated pictures are never presented as our work.
6. **We never claim a status we do not have.** We are a handyman service: not licensed, not a contractor, not movers. "Insured" appears only through the `insured` flag in `src/build.py`, once the policy is active. No electrical or plumbing services; for those we send people to a licensed pro.
7. **Four languages, one site.** English, Russian, Ukrainian and Spanish change together. Clients may write in any language.
8. **Tools before articles.** A page earns its place by giving the visitor a result: a price, a plan, a preview.
9. **A link answers the next question.** It stands in the sentence where the question comes up and its words are that question or a fact. Two to four on a page, one of them a step closer to the request; no "read more" lists, no links to stores. How to write them and where new ones come from: `principles/LINKS.md`. `src/links.json` holds them, `src/links.py` stops the build when a rule breaks.

Before merging, ask: can a first-time visitor on a phone say what we do, what it costs and what to press, without scrolling back?
