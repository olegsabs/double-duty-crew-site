# Design principles

Tokens live in `:root` of `src/static/styles.css` (inner pages) and `src/static/v2.css` (home page), with the same values in both. Use them, do not add new colors, radii or shadows.

1. **The signature is the price tag pinned to the object.** White tag, coral price, thin stem, dot. A new scene shows its price the same way.
2. **One coral button per screen.** The second action is outlined. Coral is an accent, never a background for sections.
3. **Two typefaces.** Fraunces for headlines in English and Spanish. It has no Cyrillic, so Russian and Ukrainian headlines are Inter. Text is Inter. Fonts are served from our own `/fonts/`.
4. **One icon hand.** 24 grid, 1.65 line, round ends, `currentColor`, no fills. No emoji or symbols in place of icons.
5. **Lines, not boxes.** Cards sit on thin lines without shadows. Headline left, content in the second column; one column on a phone.
6. **Motion answers the finger.** 220 to 350 ms, one moving scene per ad page, nothing moves next to the form, `prefers-reduced-motion` is respected.
7. **Heavy things wait.** Film, 3D and maps load when the visitor gets near them. The first screen waits for nothing from another domain.
8. **No weak photos.** A blurry or plain picture is worse than none.
9. **Readable and tappable.** Text contrast at least 4.5:1, field borders 3:1, touch targets 44 px.
10. **Every page ends with the evening room.** One footer for the home page and the inner pages (`evening()` in `src/build.py`, `src/static/foot.css`): our own 3D render, a lamp the visitor can switch, the phone in large type, all services. The room pictures are `src/static/rooms/eve/`; a new render gets a new file name.

Check before merging: widths 360, 390, 768 and 1440, all four languages, no sideways scroll, a clean console, and the path to a request with `/api/lead` faked.
