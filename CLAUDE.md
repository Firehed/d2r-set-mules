# Working on this repo

A static reference site for Diablo II: Resurrected. Read README.md for the
layout, build commands, and how to add a page.

## What the site is

- Plain reference material, used mostly on an iPad during offline/solo play.
  Each page stands alone and is reached from the site header; pages don't
  link to each other.
- No saved state: no localStorage, cookies, or "my items" trackers. Anything
  interactive resets on reload.
- Data comes from the game files (`data/`, via `fetch_data.py`) wherever
  possible, so a patch updates the site by rebuilding. Hand-entered tables go
  in `transcribed/` with a note on where they came from.

## How pages are built

- The build writes finished HTML. A page must be fully readable with
  JavaScript off; scripts only enhance it (filtering, pickers, highlighting).
  Controls that only work with JS start `hidden` and the script reveals them.
- Logic and numbers live in Python (`d2r/<page>.py`). If a script needs
  computed values, the build embeds them as JSON
  (`<script type="application/json">`); don't reimplement the calculation in JS.
- Prose and page structure go in `templates/<page>.html`; Python fills
  `$slots` with escaped HTML. Escape every game-data string with
  `html.escape`.
- No scroll areas inside the page. Tables sit in `.table-wrap`, which clips
  rather than scrolls, so a table has to fit: give text columns
  `class="text"` so they wrap. Give the table `class="stack"` and each cell a
  `data-label` so it turns into labeled blocks below 600px.
- Pages of grouped tables with a text filter use `static/filter.js` (see its
  header comment for the markup) rather than their own filter code.
- Styles: `static/site.css` holds the shared tokens and components (panels,
  tables, controls, header). Page CSS/JS goes in `static/<page>.css` / `.js`.
  Each page picks an accent via its `theme`.
- Game text: `GameData.text()` prefers `allstrings-eng.json` (the current
  game's strings) over `localestrings-eng.json` (older, a few stale names).
  Item stats are worded in `d2r/stats.py`; add new property codes there.
- Python stays standard-library only and runs on 3.9 (the local
  `python3`): no `match`, no backslashes inside f-string expressions.

## Checking changes

- Run `python3 -I build.py`; it rebuilds `site/` from scratch.
- Look at the pages in a browser at desktop and iPad widths (about 1280, 1180
  and 820px) and at phone width (390px), with and without JavaScript. Nothing
  should scroll sideways. Interactions should work by touch: tap targets at
  least ~44px where they're primary controls, no hover-only information.
- If you touch `d2r/mules.py`, `git diff exports/` should be empty unless the
  change is meant to move items.
