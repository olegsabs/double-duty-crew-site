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

## Paths served by other Workers

`doubledutycrew.com/lens*` belongs to the Worker `hq-lens` in the private HQ repository (its spec 103),
not to this site. Do not create pages under `/lens/`; the site only keeps it out of search
(`robots.txt` in `src/build.py`).
