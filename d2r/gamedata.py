"""Reading the D2R game data that fetch_data.py downloads into data/."""
import json

# Some runewords and recipes are ladder-only for a range of seasons. Update
# this when a new season starts; it only decides what gets a Ladder tag.
CURRENT_LADDER_SEASON = 13


def ladder_only(raw):
    first, last = raw.get("firstLadderSeason"), raw.get("lastLadderSeason")
    return bool(first) and first <= CURRENT_LADDER_SEASON <= last


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class GameData:
    def __init__(self, data_dir):
        self.dir = data_dir
        # allstrings is the current game's string table; localestrings is the
        # older one, with a few stale names ("Patter", "Flame"). Prefer the new.
        self.strings = load(data_dir / "allstrings-eng.json")
        self.old_strings = load(data_dir / "localestrings-eng.json")
        self.bases = {}  # item code -> (source file, base item record)
        for f in ("weapons.json", "armor.json", "misc.json"):
            for b in load(data_dir / f).values():
                self.bases[b["code"]] = (f, b)

    def file(self, name):
        return load(self.dir / name)

    def text(self, key, fallback=None):
        return self.strings.get(key) or self.old_strings.get(key) or fallback or key

    def base_name(self, code):
        return self.text(code, self.bases[code][1]["name"])
