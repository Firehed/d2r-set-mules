"""The runewords page: every runeword, grouped by the slot it goes in.

A runeword that fits more than one slot (Spirit in a sword or a shield) is
listed under each, because the runes add different bonuses by slot and the
stats shown include them, as the game's tooltip does.
"""
from html import escape

from .site import Page, template
from .stats import Prop, StatText

# Ladder-only runewords carry the seasons they're ladder-only for. Update this
# when a new season starts; it only decides which ones get the Ladder tag.
CURRENT_LADDER_SEASON = 13

# Slot -> (item types in it, which rune bonuses apply), in page order.
SLOTS = [
    ("Weapons", "weapon", ["weap", "mele", "miss", "swor", "axe", "mace", "club", "hamm", "scep", "wand",
                           "staf", "pole", "spea", "knif", "h2h"]),
    ("Body Armor", "helm", ["tors"]),
    ("Helms", "helm", ["helm"]),
    ("Shields", "shield", ["shld", "pala", "ashd", "head", "grim"]),
]
TYPE_NAMES = {
    "weap": "Any weapon", "mele": "Melee weapons", "miss": "Missile weapons",
    "swor": "Swords", "axe": "Axes", "mace": "Maces", "club": "Clubs", "hamm": "Hammers", "scep": "Scepters",
    "wand": "Wands", "staf": "Staves", "pole": "Polearms", "spea": "Spears", "knif": "Daggers", "h2h": "Claws",
    "tors": "Body armor", "helm": "Helms",
    "shld": "Any shield", "pala": "Paladin shields", "ashd": "Paladin shields",
    "head": "Necromancer heads", "grim": "Warlock grimoires",
}


def rune_name(game, code):
    return game.text(code).removesuffix(" Rune")


def rune_mods(gems, code, kind):
    g = next(v for v in gems.values() if v.get("code") == code)
    return [Prop(g[f"{kind}Mod{i}Code"], g.get(f"{kind}Mod{i}Param"), g.get(f"{kind}Mod{i}Min"), g.get(f"{kind}Mod{i}Max"))
            for i in range(1, 4) if g.get(f"{kind}Mod{i}Code")]


def runewords(game):
    """Every runeword that can be made, once per slot it fits."""
    stats = StatText(game)
    gems = game.file("gems.json")
    slot_of = {t: (slot, kind) for slot, kind, types in SLOTS for t in types}
    rows = []
    for raw in game.file("runes.json").values():
        if not raw.get("complete"):
            continue
        runes = [raw[f"Rune{i}"] for i in range(1, 7) if raw.get(f"Rune{i}")]
        own = [Prop(raw[f"T1Code{i}"], raw.get(f"T1Param{i}"), raw.get(f"T1Min{i}"), raw.get(f"T1Max{i}"))
               for i in range(1, 8) if raw.get(f"T1Code{i}")]
        types = [raw[f"itype{i}"] for i in range(1, 7) if raw.get(f"itype{i}")]
        excluded = [raw[f"etype{i}"] for i in range(1, 4) if raw.get(f"etype{i}")]
        first, last = raw.get("firstLadderSeason"), raw.get("lastLadderSeason")
        for t in types:
            if t not in slot_of:
                raise SystemExit(f"Unknown item type {t!r} for {raw['*Rune Name']}: add it to SLOTS and TYPE_NAMES")
        for slot, kind, _ in SLOTS:
            here = [t for t in types if slot_of[t][0] == slot]
            if not here:
                continue
            props = own + [p for r in runes for p in rune_mods(gems, r, kind)]
            rows.append({
                "name": game.text(raw["Name"]),
                "slot": slot,
                "runes": [rune_name(game, r) for r in runes],
                "level": max(game.bases[r][1]["levelreq"] for r in runes),
                "bases": [TYPE_NAMES[t] for t in here] + [f"not {TYPE_NAMES[t].lower()}" for t in excluded],
                "ladder": bool(first) and first <= CURRENT_LADDER_SEASON <= last,
                "stats": stats.describe(props),
            })
    rows.sort(key=lambda r: (r["level"], r["name"]))
    return rows


def search_text(r):
    return " ".join([r["name"], *r["runes"], *r["bases"], *r["stats"], "ladder" if r["ladder"] else ""]).lower()


def row_html(r):
    ladder = ' <span class="pill">Ladder</span>' if r["ladder"] else ""
    sockets = f'{len(r["runes"])} sockets'
    stats = "".join(f"<li>{escape(s)}</li>" for s in r["stats"])
    return (
        f'<tr data-name="{escape(r["name"])}" data-level="{r["level"]}" data-search="{escape(search_text(r))}">'
        f'<td class="name"><b>{escape(r["name"])}</b>{ladder}'
        f'<span class="runes">{" ".join(escape(x) for x in r["runes"])}</span><span class="muted">{sockets}</span></td>'
        f'<td class="num r" data-label="Level">{r["level"]}</td>'
        f'<td class="bases" data-label="Bases">{escape(", ".join(r["bases"]))}</td>'
        f'<td><ul class="stats">{stats}</ul></td></tr>')


def build(game):
    rows = runewords(game)
    sections = []
    for slot, _, _ in SLOTS:
        members = [r for r in rows if r["slot"] == slot]
        sections.append(template(
            "runewords-slot.html",
            slot=escape(slot), count=len(members),
            rows="".join(row_html(r) for r in members)))
    return Page(
        file="runewords.html", section="Items", label="Runewords", title="Runewords", theme="runewords",
        lede=f"Ladder: ladder-only in season {CURRENT_LADDER_SEASON}.",
        body=template("runewords.html", sections="\n".join(sections)),
        styles=["runewords.css"], scripts=["runewords.js"],
    )
