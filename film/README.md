# ddc-film: frames of the scroll film

Static assets only, on the route `doubledutycrew.com/film/*`. No code runs here and nothing in it can touch the quote form.

1. On the machine that holds the film team's package, copy one version into `film/assets/film/<version>/` (for example
   `film/assets/film/dd01-1a2b3c4d/home/stage/...`). Never edit or reuse a published version folder.
2. From `film/`: `npx -y wrangler deploy`. Every deploy replaces the whole asset set, so keep the version the live page uses.
3. Check `https://doubledutycrew.com/film/<version>/home/stage/meta.json` answers 200 with a one-year cache header.
4. Only then set `SITE["film"]` in `src/build.py` (`on`, `version`) in one site commit. `on: False` builds the page without the film.

Free-plan limits that matter: 20,000 files a version, 25 MiB a file. The frames are ignored by git (`.gitignore`).
