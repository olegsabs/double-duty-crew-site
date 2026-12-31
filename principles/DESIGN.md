# Design principles

Tokens live in `:root` of `src/static/styles.css` (inner pages) and `src/static/v2.css` (home page), with the same values in both. Use them, do not add new colors, radii or shadows.

1. **The signature is the price tag pinned to the object.** White tag, coral price, thin stem, dot. A new scene shows its price the same way. On city pages the tag is also a link: a tap puts that thing into the request.
2. **One coral button per screen.** The second action is outlined. Coral is an accent, never a background for sections.
3. **Two typefaces.** Fraunces for headlines in English and Spanish. It has no Cyrillic, so Russian and Ukrainian headlines are Inter. Text is Inter. Fonts are served from our own `/fonts/`.
4. **One icon hand.** 24 grid, 1.65 line, round ends, `currentColor`, no fills. No emoji or symbols in place of icons.
5. **Lines, not boxes.** Cards sit on thin lines without shadows. Headline left, content in the second column; one column on a phone.
6. **Motion answers the finger.** 220 to 350 ms, one moving scene per ad page, nothing moves next to the form, `prefers-reduced-motion` is respected.
7. **Heavy things wait.** Film, 3D and maps load when the visitor gets near them. The first screen waits for nothing from another domain.
8. **No weak photos.** A blurry or plain picture is worse than none.
9. **Readable and tappable.** Text contrast at least 4.5:1, field borders 3:1, touch targets 44 px.
10. **Every page ends with the evening room.** One footer for the home page and the inner pages (`evening()` in `src/build.py`, `src/static/foot.css`): our own 3D render, a lamp the visitor can switch, the phone in large type, all services. The room pictures are `src/static/rooms/eve/`; a new render gets a new file name.
11. **A full screen never looks like the end.** Wherever a scene holds the window, it says at rest that the page goes on, and its last picture shows the edge of the next section
    in that section's own color (`film_way_on()` in `src/build.py`). It speaks when the hand stops, steps aside when the page moves, and never lies on the words.

## Redesigning a page or a block

"Make it better" is not a task. Write these down before starting:

1. **The score.** What the page is now out of 10, what is weak, and that the target is 10.
2. **One reference and why.** What exactly works in it: the rhythm, the light, the way it moves. Take the idea, never copy the page.
3. **What stays untouched.** Texts, prices, links, structure, the request form and the tokens above, unless the task names them.
4. **A fresh pair of eyes.** When it looks done, a reviewer who did not build it sees the screenshots and the goal and names what is weakest. Then one more full pass, two rounds at most.
5. **Two checks at the end.** First that nothing from point 3 changed, then the look.

Check before merging: widths 360, 390, 768 and 1440, all four languages, no sideways scroll, a clean console, and the path to a request with `/api/lead` faked.
