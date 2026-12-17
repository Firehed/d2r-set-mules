"""The cube recipes page: every Horadric Cube recipe, grouped by what it's for.

Inputs are named from the recipe's item codes, using the game's own names.
Results are named from the output when it's a specific item (a rune, a
unique) and from the recipe's description otherwise ("Socketed Weapon"),
since generic outputs keep the input item and have no name of their own.
"""
import re
from html import escape

from .gamedata import CURRENT_LADDER_SEASON, ladder_only
from .site import Page, template
from .stats import Prop, StatText

GROUPS = [
    "Sockets and rerolls", "Upgrades and repairs", "Crafting", "Rings, amulets and weapons",
    "Runes and gems", "Potions and ammo", "Quests and portals",
]

# Item type codes used as recipe inputs. An unknown one fails the build.
TYPE_NAMES = {
    "any": "Item", "armo": "Armor", "weap": "Weapon", "tors": "Body Armor", "helm": "Helm", "shld": "Shield",
    "belt": "Belt", "amul": "Amulet", "ring": "Ring", "axe": "Axe", "knif": "Dagger", "spea": "Spear",
    "staf": "Staff", "swor": "Sword", "blun": "Blunt Weapon", "rod": "Staff, Wand or Scepter",
    "gem0": "Chipped Gem", "gem1": "Flawed Gem", "gem2": "Standard Gem", "gem3": "Flawless Gem", "gem4": "Perfect Gem",
    "gemd": "Diamond", "gemr": "Ruby", "gemz": "Skull", "hpot": "Healing Potion", "mpot": "Mana Potion",
}
# Property groups a unique refers to that aren't defined, so add nothing.
UNDEFINED_GROUPS = {"Gelid-Affix5"}  # Renewed Cold Rupture; no charm has an Affix5
# Input qualifiers, as words before the name (in this order) or after it.
TIER = {"bas": "Normal", "exc": "Exceptional", "eli": "Elite"}
QUALITY = {"low": "Low Quality", "nor": "Normal", "hiq": "Superior", "mag": "Magic", "set": "Set",
           "rar": "Rare", "uni": "Unique", "crf": "Crafted"}
AFTER = {"sock": "socketed", "nos": "no sockets", "noe": "not ethereal", "eth": "ethereal", "upg": "any tier"}


def parse(token):
    name, *quals = token.strip('"').split(",")
    qty = next((int(q[4:]) for q in quals if q.startswith("qty=")), 1)
    return name, [q for q in quals if not q.startswith("qty=")], qty


class Recipes:
    def __init__(self, game):
        self.game = game
        self.stats = StatText(game)
        self.uniques = {u["index"]: u for u in game.file("uniqueitems.json").values() if "index" in u}
        self.prefixes = game.file("magicprefix.json")
        self.suffixes = game.file("magicsuffix.json")
        self.groups = game.file("propertygroups.json")

    # --- Names ----------------------------------------------------------------

    def item_name(self, code):
        if code in self.uniques or code in self.game.bases:
            return self.game.text(code)
        if code in TYPE_NAMES:
            return TYPE_NAMES[code]
        raise SystemExit(f"Unknown cube input {code!r}: add it to TYPE_NAMES in d2r/cube.py")

    def input_name(self, token):
        code, quals, qty = parse(token)
        unknown = [q for q in quals if q not in TIER and q not in QUALITY and q not in AFTER]
        if unknown:
            raise SystemExit(f"Unknown cube qualifier {unknown} in {token!r}: add it to d2r/cube.py")
        before = [TIER[q] for q in quals if q in TIER] + [QUALITY[q] for q in quals if q in QUALITY]
        after = [AFTER[q] for q in quals if q in AFTER]
        name = " ".join([*before, self.item_name(code)]) + (f" ({', '.join(after)})" if after else "")
        return f"{name} ×{qty}" if qty > 1 else name

    # --- Stats ----------------------------------------------------------------

    def affix_props(self, table, row):
        a = table[str(row)]  # keyed by row number, which pre=/suf= give
        return [Prop(a[f"mod{i}code"], a.get(f"mod{i}param"), a.get(f"mod{i}min"), a.get(f"mod{i}max"))
                for i in range(1, 4) if a.get(f"mod{i}code")]

    def unique_lines(self, u):
        """A unique's stats. A property group adds either all of its stats
        (pick mode 0) or one "One of" line listing its choices."""
        plain, lines = [], []
        for i in range(1, 13):
            code = u.get(f"prop{i}")
            if not code or code in UNDEFINED_GROUPS:
                continue
            if code in self.groups:
                g = self.groups[code]
                choices = [Prop(g[f"Prop{j}"], g.get(f"ParMin{j}"), g.get(f"ModMin{j}"), g.get(f"ModMax{j}"))
                           for j in range(1, 10) if g.get(f"Prop{j}")]
                if g.get("PickMode") == 0:
                    plain += choices
                else:
                    lines.append("One of: " + " / ".join(self.stats.describe([c])[0] for c in choices))
            else:
                plain.append(Prop(code, u.get(f"par{i}"), u.get(f"min{i}"), u.get(f"max{i}")))
        return self.stats.describe(plain) + lines

    # --- Recipes --------------------------------------------------------------

    def group_of(self, raw):
        item, quals, _ = parse(raw["output"])
        mods = [raw.get(f"mod {i}") for i in range(1, 6)]
        src, base = self.game.bases.get(item, (None, {}))
        kind = base.get("type", "")
        affixed = any(q[:4] in ("pre=", "suf=") for q in quals)
        if "crf" in quals or item in self.uniques:
            return "Crafting"
        if base.get("quest"):
            return "Quests and portals"
        if kind == "rune" or kind.startswith("gem"):
            return "Runes and gems"
        if "exc" in quals or "eli" in quals or "rep" in quals or (item == "usetype" and quals == ["nor"]):
            return "Upgrades and repairs"
        rerolled = item == "usetype" and quals[:1] in (["mag"], ["rar"]) and not affixed
        if "sock" in mods or "uns" in quals or any(q.startswith("sock=") for q in quals) or rerolled:
            return "Sockets and rerolls"
        if affixed or src == "weapons.json" or kind in ("amul", "ring"):
            return "Rings, amulets and weapons"
        if src == "misc.json" and (kind.endswith("pot") or kind in ("bowq", "xboq")):
            return "Potions and ammo"
        return "Quests and portals"

    def recipe(self, raw):
        description = re.sub(r"\s+", " ", raw["description"])
        result = re.sub(r"^1 ", "", description.split("->")[1].strip())  # some count the single result
        item, quals, _ = parse(raw["output"])
        lines = self.stats.describe([
            Prop(raw[f"mod {i}"], raw.get(f"mod {i} param"), raw.get(f"mod {i} min"), raw.get(f"mod {i} max"))
            for i in range(1, 6) if raw.get(f"mod {i}")])
        if item in self.uniques:
            result = self.game.text(item)
            lines = self.unique_lines(self.uniques[item]) + lines
        for q in quals:
            if q.startswith("pre="):
                lines = self.stats.describe(self.affix_props(self.prefixes, int(q[4:]))) + lines
            if q.startswith("suf="):
                lines = self.stats.describe(self.affix_props(self.suffixes, int(q[4:]))) + lines
        return {
            "group": self.group_of(raw),
            "inputs": [self.input_name(raw[f"input {i}"]) for i in range(1, 8) if raw.get(f"input {i}")],
            "result": result,
            "item_level": item_level(raw),
            "hell_only": raw.get("min diff") == 2,
            "ladder": ladder_only(raw),
            "stats": lines,
        }

    def all(self):
        return [self.recipe(raw) for raw in self.game.file("cubemain.json").values() if raw.get("enabled")]


def item_level(raw):
    """The result's item level: a fixed part plus shares of the character's
    and the input item's levels. Empty when the recipe doesn't set one."""
    parts = []
    if raw.get("lvl"):
        parts.append(str(raw["lvl"]))
    if raw.get("plvl"):
        parts.append(f'{raw["plvl"]}% of character level')
    if raw.get("ilvl"):
        parts.append("the item's level" if raw["ilvl"] == 100 and not parts else f'{raw["ilvl"]}% of item level')
    return " + ".join(parts)


def row_html(r, columns):
    notes = (' <span class="pill">Ladder</span>' if r["ladder"] else "") + \
            (' <span class="pill">Hell only</span>' if r["hell_only"] else "")
    search = " ".join([*r["inputs"], r["result"], *r["stats"], "ladder" if r["ladder"] else ""]).lower()
    inputs = "".join(f"<li>{escape(i)}</li>" for i in r["inputs"])
    cells = [
        f'<td class="text"><ul class="inputs">{inputs}</ul></td>',
        f'<td class="result text" data-label="Result">{escape(r["result"])}{notes}</td>',
    ]
    if "level" in columns:
        cells.append(f'<td class="text" data-label="Result ilvl">{escape(r["item_level"])}</td>')
    if "stats" in columns:
        cells.append('<td class="text"><ul class="stats">' + "".join(f"<li>{escape(s)}</li>" for s in r["stats"]) + "</ul></td>")
    return f'<tr data-name="{escape(r["result"])}|{escape(" + ".join(r["inputs"]))}" data-search="{escape(search)}">{"".join(cells)}</tr>'


def build(game):
    rows = Recipes(game).all()
    heads = {"inputs": "Inputs", "result": "Result", "level": "Result ilvl", "stats": "Stats"}
    sections = []
    for name in GROUPS:
        members = [r for r in rows if r["group"] == name]
        columns = ["inputs", "result"]
        if any(r["item_level"] for r in members):
            columns.append("level")
        if any(r["stats"] for r in members):
            columns.append("stats")
        sections.append(template(
            "cube-group.html",
            heading=escape(name), count=len(members),
            columns="".join(f"<th>{heads[c]}</th>" for c in columns),
            rows="".join(row_html(r, columns) for r in members)))
    return Page(
        file="cube.html", section="Items", label="Cube Recipes", title="Cube Recipes", theme="cube",
        lede=f"Ladder: ladder-only in season {CURRENT_LADDER_SEASON}." if any(r["ladder"] for r in rows) else "",
        body=template("cube.html", sections="\n".join(sections)),
        styles=["cube.css"], scripts=["filter.js"],
    )
