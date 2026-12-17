"""Reading the D2R game data that fetch_data.py downloads into data/."""
import json


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class GameData:
    def __init__(self, data_dir):
        self.dir = data_dir
        self.strings = load(data_dir / "localestrings-eng.json")
        # Newer items (Reign of the Warlock) only have names in allstrings.
        self.allstrings = load(data_dir / "allstrings-eng.json")
        self.bases = {}  # item code -> (source file, base item record)
        for f in ("weapons.json", "armor.json", "misc.json"):
            for b in load(data_dir / f).values():
                self.bases[b["code"]] = (f, b)

    def file(self, name):
        return load(self.dir / name)

    def text(self, key, fallback=None):
        return self.strings.get(key) or self.allstrings.get(key) or fallback or key

    def base_name(self, code):
        return self.text(code, self.bases[code][1]["name"])
