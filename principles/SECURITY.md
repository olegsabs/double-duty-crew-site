# Security principles

1. **This repository is public.** No keys, tokens, client names, phones, addresses, photos of client documents or internal notes in files, commits, issues or pull requests. Our published contact details are the only exception.
2. **Secrets live in the Worker's secret store** (`wrangler secret put`). If one ever lands in git, replace it first and clean up second.
3. **Access details for a home are never written down here** or asked for in a form: door and gate codes, alarm codes, key locations.
4. **Save first, then answer.** The Worker stores a request before it says `ok`. Notices and ad reporting come after and may fail without losing it.
5. **Ask for as little as the job needs.** A new form field needs a reason. Client photos lose camera data and GPS, get a long random address, stay out of search and delete themselves.
6. **Treat everything from a visitor as hostile.** Check the origin, limits and Turnstile on the server; escape text wherever it is shown, including the crew's own pages.
7. **Test without real people.** Use a faked `/api/lead`. A real test request needs Oleg's yes.
8. **Third-party code is a decision.** Name it in the pull request with the reason, pin the version, serve it from our own domain where possible.
9. **A closed page cannot send.** Unfinished offers stay unlisted, `noindex` and without a working form; the build must enforce it.
