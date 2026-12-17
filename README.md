# D2R Tools

Reference pages for Diablo II: Resurrected, built from the game's own data
files where possible and published as a static site on GitHub Pages.

- **Set Item Mules** / **Uniques**: every set and unique item with its
  inventory size, packed onto mule characters (10×10 stash + 10×4 inventory)
  so one of everything has a fixed place. Searchable.
- **Runewords**: every runeword by slot, with its runes, level, allowed bases,
  and stats including the runes' own bonuses for that slot. Filterable, and
  sortable by level or name.
- **Cube Recipes**: every Horadric Cube recipe, grouped by purpose, with the
  result's item level and the stats it gets. Filterable.
- **Where to Level**: for each character level, the act that keeps most of
  the monsters' experience while staying on-level, plus the whole route.

## Building

```sh
python3 -I fetch_data.py   # pull the latest game data into data/
python3 -I build.py        # write site/ and exports/
```

Open `site/index.html` to browse the result. There are no dependencies beyond
Python 3.9+.

`fetch_data.py` takes an optional version (e.g. `3.4.95032`) to pin a release;
the version in use is recorded in `data/SOURCE.json`. After a patch, rebuild
and check `git diff exports/` to see what changed. Adding sets will usually
move the sets after them alphabetically to different mules.

## Layout

```
build.py          entry point: builds every page, writes site/ and exports/
fetch_data.py     downloads game data into data/
d2r/              one module per page family, plus the shared shell
  site.py           Page, header nav, layout, writing site/
  gamedata.py       reading data/
  stats.py          item stats as readable text (shared by item pages)
  mules.py          item lists, mule packing, the two mule pages
  runewords.py      the runewords page
  cube.py           the cube recipes page
  leveling.py       the leveling page
templates/        page HTML with $slots the build fills in
static/           site.css and filter.js (shared) and each page's own .css/.js
data/             game data from d2data (fetched; don't edit)
transcribed/      tables typed in by hand from other sources
exports/          generated item lists and mule plans (committed)
site/             the built site (not committed; the deploy builds it)
```

Pages are written as finished HTML at build time and read fine without
JavaScript. Each page's script only adds interaction on top: search and
highlighting on the mule pages, the level picker and chart scrubbing on the
leveling page.

### Adding a page

1. Write `d2r/<name>.py` with a `build(...)` function that returns a `Page`
   (see `d2r/site.py`). Render the content into `templates/<name>.html`.
2. Put page-specific styles and script in `static/<name>.css` / `.js`; reuse
   what `static/site.css` already provides first.
3. Add it to the `pages` list in `build.py`. That list sets the header order;
   pages with the same `section` are grouped in the header.

## Mule layout rules

Sets:
- Each set is placed whole in a single grid (stash or inventory), never split.
- Sets are placed in alphabetical order, so each mule holds a contiguous
  A–Z range of sets.
- Sets that can't drop (currently Warlord's Glory) are listed but not placed.

Uniques:
- Items are grouped by class (`UNIQUE_GROUPS` in `d2r/mules.py`); small
  related classes share a group, e.g. Gloves, Boots & Belts.
- Each group goes whole onto the first mule with room for it, so small groups
  fill gaps left by bigger ones.
- Groups too big for one mule (body armor, swords, axes, polearms) split by
  tier, lowest first, and are labeled "1 of 2", "2 of 2".
- A new item type in a future patch stops the build with a message saying
  where to add it.

To change the grid sizes, edit `GRIDS` in `d2r/mules.py`.

### Exports

- `set_items.csv` / `.json`: every set item: set, name, base, slot, size
  (cells), level requirement, Classic vs. expansion, whether it drops, and
  where it goes (mule, grid, 1-indexed col/row).
- `unique_items.csv` / `.json`: every unique that can drop: name, type,
  storage group, base, tier, size, level requirement, and location.
- `mule_plan.json` / `unique_mule_plan.json`: each mule's contents with
  0-indexed x/y from the top-left of each grid.

## Runewords

Runewords come from `runes.json`, rune bonuses from `gems.json`. Stat text is
worded in `d2r/stats.py`, one entry per property code; a code it doesn't know
stops the build. The Ladder tag (here and on cube recipes) depends on
`CURRENT_LADDER_SEASON` in `d2r/gamedata.py`, which needs bumping when a
season starts.

## Cube recipes

Recipes come from `cubemain.json`. Inputs are named from their item codes
(`TYPE_NAMES` in `d2r/cube.py` covers item types; an unknown code stops the
build). Results use the output item's name when it's a specific item and the
recipe's description otherwise. Stats come from the recipe's mods, the
prefix/suffix it forces (`magicprefix.json`, `magicsuffix.json`), or the
unique it makes, including property groups (`propertygroups.json`), shown as
"One of" lines. `Recipes.group_of` sorts recipes into groups by their output.
The item level column is the result's item level, built from the recipe's
`lvl`, `plvl` (share of character level) and `ilvl` (share of the input
item's level).

## Leveling data

`transcribed/xp_table.json` is a community leveling table typed in by hand:
the share of experience kept in each act at each character level, each act's
average base experience per kill, and the level 70+ experience penalty.
`d2r/leveling.py` works out the route from it; its thresholds are constants
at the top of that file.

## Hosting

On every push to `main`, `.github/workflows/pages.yml` runs the build and
deploys `site/` to GitHub Pages (Pages source: "GitHub Actions").

## Data source

Game data is from [`@blizzhackers/d2data`](https://www.npmjs.com/package/@blizzhackers/d2data),
which converts the D2R data files to JSON (MIT licensed, see `data/LICENSE`).
Item sizes come from the base item's `invwidth`/`invheight`.
