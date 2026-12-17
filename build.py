#!/usr/bin/env python3
"""Build the site into site/ and the item lists into exports/.

Usage: python3 -I build.py [data dir]

Reads the game data from data/ (see fetch_data.py) unless another directory
is given, and hand-entered tables from transcribed/.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # -I leaves the script's own folder off the path

from d2r import cube, leveling, mules, runewords, site  # noqa: E402
from d2r.gamedata import GameData  # noqa: E402


def main():
    if len(sys.argv) > 2:
        raise SystemExit(__doc__)
    game = GameData(Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / "data")

    # Header order follows this list; the first page is the home page.
    pages = [
        *mules.build(game, ROOT / "exports"),
        runewords.build(game),
        cube.build(game),
        leveling.build(ROOT / "transcribed" / "xp_table.json"),
    ]
    site.write(pages, ROOT / "site")


if __name__ == "__main__":
    main()
