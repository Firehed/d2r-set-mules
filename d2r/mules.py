"""Set and unique item lists, their mule layout plans, and the two mule pages.

Each set or unique item group is packed onto mule characters (stash plus
inventory grids) so one of everything has a fixed place to live.
"""
import csv
import json
import re
from html import escape

from .site import Page, template

GRIDS = [("Stash", 10, 10), ("Inventory", 10, 4)]  # name, width, height

# Base item type code -> slot label used for display and ordering within a set.
SLOT_ORDER = ["Helm", "Armor", "Weapon", "Shield", "Gloves", "Belt", "Boots", "Amulet", "Ring"]
TYPE_SLOT = {
    "helm": "Helm", "circ": "Helm", "pelt": "Helm", "phlm": "Helm",
    "tors": "Armor", "glov": "Gloves", "belt": "Belt", "boot": "Boots",
    # head = Necromancer shrunken head, grim = Warlock grimoire
    "shie": "Shield", "ashd": "Shield", "head": "Shield", "grim": "Shield",
    "amul": "Amulet", "ring": "Ring",
}

# Base item type code -> display label for uniques. The game's own type names
# for charms are off by one (cm2 "Large Charm" is typed mcha), so these are
# spelled out by hand. An unknown code fails the build: add it here and to
# UNIQUE_GROUPS.
UNIQUE_TYPES = {
    "helm": "Helm", "circ": "Circlet", "pelt": "Druid Pelt", "phlm": "Barbarian Helm",
    "tors": "Body Armor", "shie": "Shield",
    "ashd": "Paladin Shield", "head": "Necromancer Head", "grim": "Warlock Grimoire",
    "glov": "Gloves", "boot": "Boots", "belt": "Belt",
    "amul": "Amulet", "ring": "Ring", "jewl": "Jewel",
    "scha": "Small Charm", "mcha": "Large Charm", "lcha": "Grand Charm",
    "swor": "Sword", "axe": "Axe", "club": "Club", "mace": "Mace", "hamm": "Hammer",
    "scep": "Scepter", "pole": "Polearm", "spea": "Spear", "bow": "Bow", "xbow": "Crossbow",
    "staf": "Staff", "wand": "Wand", "knif": "Dagger",
    "jave": "Javelin", "taxe": "Throwing Axe", "tkni": "Throwing Knife",
    "abow": "Amazon Bow", "aspe": "Amazon Spear", "ajav": "Amazon Javelin",
    "h2h": "Assassin Katar", "h2h2": "Assassin Claw", "orb": "Sorceress Orb",
}

# Storage groups, in mule order. A group stays together on one mule when it
# fits; otherwise it splits by item tier across as many mules as it needs.
UNIQUE_GROUPS = [
    ("Helms & Circlets", ["helm", "circ", "pelt", "phlm"]),
    ("Body Armor", ["tors"]),
    ("Shields", ["shie"]),
    ("Class Shields", ["ashd", "head", "grim"]),
    ("Gloves, Boots & Belts", ["glov", "boot", "belt"]),
    ("Amulets, Rings & Jewels", ["amul", "ring", "jewl"]),
    ("Charms", ["scha", "mcha", "lcha"]),
    ("Swords", ["swor"]),
    ("Axes", ["axe"]),
    ("Clubs & Maces", ["club", "mace"]),
    ("Hammers", ["hamm"]),
    ("Scepters", ["scep"]),
    ("Polearms", ["pole"]),
    ("Spears", ["spea"]),
    ("Bows", ["bow"]),
    ("Crossbows", ["xbow"]),
    ("Staves", ["staf"]),
    ("Wands", ["wand"]),
    ("Daggers", ["knif"]),
    ("Throwing Weapons", ["jave", "taxe", "tkni"]),
    ("Class Weapons", ["abow", "aspe", "ajav", "h2h", "h2h2", "orb"]),
]
TIERS = ["Normal", "Exceptional", "Elite"]

FACET_ELEMENT = {"dmg-ltng": "Lightning", "dmg-cold": "Cold", "dmg-fire": "Fire", "dmg-pois": "Poison"}
FACET_TRIGGER = {"death-skill": "on death", "levelup-skill": "on level-up"}


# --- Item lists ---------------------------------------------------------------

def tier_of(base):
    for tier, field in zip(TIERS, ("normcode", "ubercode", "ultracode")):
        if base.get(field) == base["code"]:
            return tier
    return None


def set_items(game):
    sets = game.file("sets.json")
    items = []
    for raw in game.file("setitems.json").values():
        src, base = game.bases[raw["item"]]
        set_key = raw["set"]
        items.append({
            "set": game.text(set_key),
            "name": game.text(raw["index"]),
            "base": game.base_name(raw["item"]),
            "slot": "Weapon" if src == "weapons.json" else TYPE_SLOT[base["type"]],
            "width": base["invwidth"],
            "height": base["invheight"],
            "req_level": raw.get("lvl req"),
            "expansion": bool(sets[set_key].get("expansion")),
            "obtainable": raw.get("spawnable") == 1,
        })
    items.sort(key=lambda i: (i["set"].lower(), SLOT_ORDER.index(i["slot"]), i["name"]))
    return items


def facet_name(raw):
    props = [raw.get(f"prop{n}") for n in range(1, 13)]
    element = next(FACET_ELEMENT[p] for p in props if p in FACET_ELEMENT)
    trigger = next(FACET_TRIGGER[p] for p in props if p in FACET_TRIGGER)
    return f"{element}, {trigger}"


def unique_items(game):
    group_of = {code: g for g, codes in UNIQUE_GROUPS for code in codes}
    items = []
    for raw in game.file("uniqueitems.json").values():
        if raw.get("spawnable") != 1:
            continue
        _, base = game.bases[raw["code"]]
        code = base["type"]
        if code not in UNIQUE_TYPES or code not in group_of:
            raise SystemExit(f"Unknown item type {code!r} for {raw['index']}: add it to UNIQUE_TYPES and UNIQUE_GROUPS")
        items.append({
            "name": game.text(raw["index"]),
            "type": UNIQUE_TYPES[code],
            "group": group_of[code],
            "base": game.base_name(raw["code"]),
            "tier": tier_of(base),
            "width": base["invwidth"],
            "height": base["invheight"],
            "req_level": raw.get("lvl req"),
            "_raw": raw,
        })

    # Rainbow Facets share one name across eight variants; other repeated
    # names differ by base.
    seen = {}
    for it in items:
        seen.setdefault(it["name"], []).append(it)
    for name, dupes in seen.items():
        if len(dupes) > 1:
            for it in dupes:
                suffix = facet_name(it["_raw"]) if name == "Rainbow Facet" else it["base"]
                it["name"] = f"{name} ({suffix})"
    for it in items:
        del it["_raw"]

    order = {g: n for n, (g, _) in enumerate(UNIQUE_GROUPS)}
    types = list(UNIQUE_TYPES.values())
    items.sort(key=lambda i: (order[i["group"]], types.index(i["type"]),
                              TIERS.index(i["tier"]) if i["tier"] else 0, i["req_level"] or 0, i["name"]))
    return items


# --- Packing ------------------------------------------------------------------

class Grid:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.cells = [[None] * w for _ in range(h)]

    def find(self, iw, ih):
        # Column-major first fit: fills left-to-right in vertical bands, which
        # keeps each set in a tidy cluster instead of a long horizontal smear.
        for x in range(self.w - iw + 1):
            for y in range(self.h - ih + 1):
                if all(self.cells[y + dy][x + dx] is None for dy in range(ih) for dx in range(iw)):
                    return x, y
        return None

    def put(self, x, y, iw, ih, tag):
        for dy in range(ih):
            for dx in range(iw):
                self.cells[y + dy][x + dx] = tag

    def used(self):
        return sum(c is not None for row in self.cells for c in row)

    def snapshot(self):
        return [row[:] for row in self.cells]

    def restore(self, snap):
        self.cells = snap


BIG_FIRST = lambda i: (-i["width"] * i["height"], -i["height"])
TALL_FIRST = lambda i: (-i["height"], -i["width"])


def pack(grids, members, orders=(BIG_FIRST,), grid_orders=None):
    """Place every member somewhere in `grids`, or nothing at all.

    Tries each item order x grid order until one fits everything. Returns a
    list of (item, grid, (x, y)) or None.
    """
    for grid_order in grid_orders or [grids]:
        for order in orders:
            snaps = [g.snapshot() for g in grids]
            placed = []
            for item in sorted(members, key=order):
                for grid in grid_order:
                    pos = grid.find(item["width"], item["height"])
                    if pos is not None:
                        grid.put(*pos, item["width"], item["height"], item["name"])
                        placed.append((item, grid, pos))
                        break
                else:
                    break
            if len(placed) == len(members):
                return placed
            for g, s in zip(grids, snaps):
                g.restore(s)
    return None


def pack_hard(grids, members):
    """pack() with every heuristic; used where a tight fit matters."""
    return pack(grids, members, orders=(BIG_FIRST, TALL_FIRST), grid_orders=[grids, grids[::-1]])


def new_mule(mules):
    m = {"grids": [Grid(*g) for g in GRIDS], "groups": [], "placements": []}
    mules.append(m)
    return m


def record(mule, group, placed, key):
    if group not in mule["groups"]:
        mule["groups"].append(group)
    for item, grid, (x, y) in placed:
        mule["placements"].append({
            "group": group, "key": item[key], "name": item["name"], "grid": grid.name,
            "x": x, "y": y, "width": item["width"], "height": item["height"],
        })


def plan_set_mules(items):
    by_set = {}
    for it in items:
        if it["obtainable"]:
            by_set.setdefault(it["set"], []).append(it)

    mules = []
    mule = new_mule(mules)
    # Strict alphabetical order so each mule covers a contiguous A–Z range;
    # a set never splits across grids or mules.
    for set_name in sorted(by_set, key=str.lower):
        members = by_set[set_name]
        for attempt in range(2):
            placed = None
            for grid in mule["grids"]:
                placed = pack([grid], members)
                if placed:
                    break
            if placed:
                break
            mule = new_mule(mules)
        else:
            raise SystemExit(f"{set_name} does not fit on an empty mule")
        record(mule, set_name, placed, "set")
    return mules


def tier_label(chunk):
    tiers = [t for t in TIERS if any(i["tier"] == t for i in chunk)]
    if not tiers:
        return None
    return tiers[0] if len(tiers) == 1 else f"{tiers[0]}–{tiers[-1]}"


def plan_unique_mules(items):
    mules = []
    for group, _ in UNIQUE_GROUPS:
        remaining = [i for i in items if i["group"] == group]  # already tier-sorted
        chunks = []
        while remaining:
            # Whole (rest of the) group into the first mule with room for it.
            for m in mules:
                placed = pack_hard(m["grids"], remaining)
                if placed:
                    chunks.append((m, placed))
                    remaining = []
                    break
            if not remaining:
                break
            m = new_mule(mules)
            placed = pack_hard(m["grids"], remaining)
            if placed:
                chunks.append((m, placed))
                break
            # Too big for one mule: fill this one with the lowest tiers.
            for n in range(len(remaining) - 1, 0, -1):
                placed = pack_hard(m["grids"], remaining[:n])
                if placed:
                    chunks.append((m, placed))
                    remaining = remaining[n:]
                    break
        for n, (m, placed) in enumerate(chunks, 1):
            label = group
            if len(chunks) > 1:
                tiers = tier_label([p[0] for p in placed])
                label = f"{group} {n} of {len(chunks)}" + (f" ({tiers})" if tiers else "")
            record(m, label, placed, "type")
    return mules


def plan_json(mules, summary):
    return [{
        "mule": n,
        "summary": summary(m),
        "groups": m["groups"],
        "cells_used": {g.name: g.used() for g in m["grids"]},
        "placements": m["placements"],
    } for n, m in enumerate(mules, 1)]


def add_locations(items, plan):
    names = [i["name"] for i in items]
    if len(set(names)) != len(names):
        dupes = sorted({n for n in names if names.count(n) > 1})
        raise SystemExit(f"Duplicate item names (locations would collide): {dupes}")
    spot = {p["name"]: (m["mule"], p) for m in plan for p in m["placements"]}
    for it in items:
        mule, p = spot.get(it["name"], (None, {}))
        it.update(mule=mule, grid=p.get("grid"),
                  col=p["x"] + 1 if p else None, row=p["y"] + 1 if p else None)


# --- Exports ------------------------------------------------------------------

def write_exports(out, stem, items, plan_stem, plan, **extra):
    (out / f"{stem}.json").write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(out / f"{stem}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0]))
        w.writeheader()
        w.writerows(items)
    (out / f"{plan_stem}.json").write_text(json.dumps({
        "grids": [{"name": n, "width": w, "height": h} for n, w, h in GRIDS], **extra, "mules": plan,
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


# --- Pages --------------------------------------------------------------------

def short_name(name):
    """Set item names without their set's owner: "Tal Rasha's Lidless Eye" -> "Lidless Eye"."""
    m = re.match(r"^(.+?'s?)\s+(.+)$", name)
    return m.group(2) if m else name


def abbrev(name):
    words = re.split(r"[\s-]+", re.sub(r"\s*\(.*\)$", "", name))
    return "".join(w[0] for w in words if w)[:3]


def search_text(*parts):
    """Lowercased, apostrophe-free text for the search box to match against."""
    return re.sub(r"[’']", "", " ".join(str(p) for p in parts if p).lower())


def mule_card(m, mule_label, display_name):
    keys = list(dict.fromkeys(p["key"] for p in m["placements"]))
    hue = {k: round((i * 360 / len(keys) + 140) % 360) for i, k in enumerate(keys)}
    legend = "".join(f'<span class="chip" style="--h:{hue[k]}" data-key="{escape(k)}">{escape(k)}</span>' for k in keys)
    grids = []
    for name, w, h in GRIDS:
        cells = []
        for p in m["placements"]:
            if p["grid"] != name:
                continue
            shown = display_name(p["name"])
            label = shown if p["width"] * p["height"] > 1 else abbrev(shown)
            cells.append(
                f'<div class="item" style="--h:{hue[p["key"]]};grid-column:{p["x"] + 1}/span {p["width"]};'
                f'grid-row:{p["y"] + 1}/span {p["height"]}" data-name="{escape(p["name"])}" data-key="{escape(p["key"])}" '
                f'title="{escape(p["name"])}">{escape(label)}</div>')
        grids.append(
            f'<div class="grid-box"><div class="label">{name} · <span class="mono">{m["cells_used"][name]}/{w * h}</span> cells</div>'
            f'<div class="grid" style="grid-template-rows:repeat({h},var(--cell))">{"".join(cells)}</div></div>')
    return (f'<section class="mule panel" id="mule{m["mule"]}">'
            f'<div class="mule-head"><h2>{mule_label} {m["mule"]}</h2><span class="range">{escape(m["summary"])}</span></div>'
            f'<div class="legend">{legend}</div><div class="grids">{"".join(grids)}</div></section>')


def item_rows(items, mule_label, group_key, type_key, note):
    rows, prev = [], None
    for i in items:
        where = (f'<a href="#mule{i["mule"]}">{mule_label} {i["mule"]}</a> · {i["grid"]} · col {i["col"]}, row {i["row"]}'
                 if i["mule"] else "Not placed (cannot drop)")
        classes = " ".join(c for c in ("group-start" if i[group_key] != prev else "", "" if i["mule"] else "excluded") if c)
        prev = i[group_key]
        detail = f'{i["base"]}, {i["width"]}×{i["height"]}'
        pill = f'<span class="pill">{escape(note(i))}</span>' if note(i) else ""
        rows.append(
            f'<tr class="{classes}" data-name="{escape(i["name"])}" data-mule="{i["mule"] or ""}" data-detail="{escape(detail)}" '
            f'data-search="{escape(search_text(i["name"], i[group_key], i["base"], i[type_key], note(i)))}">'
            f'<td class="name">{escape(i["name"])}</td><td>{escape(i[group_key])}</td><td>{escape(i["base"])}</td>'
            f'<td>{escape(i[type_key])}</td><td class="mono">{i["width"]}×{i["height"]}</td>'
            f'<td class="mono">{i["req_level"] or ""}</td>'
            f'<td>{pill}</td><td>{where}</td></tr>')
    return "".join(rows)


def mule_page(*, file, label, title, theme, lede, mule_label, placeholder, table_title,
              columns, items, plan, display_name, group_key, type_key, note):
    index = "".join(
        f'<a href="#mule{m["mule"]}"><b>{mule_label} {m["mule"]}</b><span>{escape(m["summary"])}</span></a>'
        for m in plan)
    body = template(
        "mules.html",
        index=index,
        placeholder=escape(placeholder),
        mule_label=escape(mule_label.lower()),
        mules="\n".join(mule_card(m, mule_label, display_name) for m in plan),
        table_title=escape(table_title),
        columns="".join(f"<th>{escape(c)}</th>" for c in columns),
        rows=item_rows(items, mule_label, group_key, type_key, note),
    )
    return Page(file=file, section="Mules", label=label, title=title, theme=theme, lede=escape(lede),
                body=body, styles=["mules.css"], scripts=["mules.js"])


def build(game, exports):
    """Write the item lists and plans to `exports` and return the two pages."""
    grid_desc = " + ".join(f"{w}×{h} {n.lower()}" for n, w, h in GRIDS)

    sets = set_items(game)
    set_plan = plan_json(plan_set_mules(sets), lambda m: f"{m['groups'][0]} – {m['groups'][-1]}")
    add_locations(sets, set_plan)
    excluded = sorted({i["set"] for i in sets if not i["obtainable"]})
    write_exports(exports, "set_items", sets, "mule_plan", set_plan, excluded=excluded)

    uniques = unique_items(game)
    uniq_plan = plan_json(plan_unique_mules(uniques), lambda m: " · ".join(m["groups"]))
    add_locations(uniques, uniq_plan)
    write_exports(exports, "unique_items", uniques, "unique_mule_plan", uniq_plan)

    n_sets = len({i["set"] for i in sets})
    set_page = mule_page(
        file="index.html", label="Set Items", title="Set Item Mules", theme="sets",
        lede=f"{len(sets)} set items across {n_sets} sets, packed onto {len(set_plan)} mules ({grid_desc}). "
             "Sets run in alphabetical order and each set stays whole in one grid."
             + (f" {', '.join(excluded)} is in the game files but has no drop source, so it is listed but not given space."
                if excluded else ""),
        mule_label="Set Mule", placeholder="Find an item, set, or base (e.g. Tal Rasha, amulet, Shako)",
        table_title="Every set item",
        columns=["Item", "Set", "Base", "Type", "Size", "Req", "Version", "Location"],
        items=sets, plan=set_plan, display_name=short_name, group_key="set", type_key="slot",
        note=lambda i: "" if i["expansion"] else "Classic",
    )
    unique_page = mule_page(
        file="uniques.html", label="Uniques", title="Unique Item Mules", theme="uniques",
        lede=f"{len(uniques)} unique items that can drop, packed onto {len(uniq_plan)} mules ({grid_desc}). "
             "Each item class stays on one mule when it fits; classes too big for one mule split by tier.",
        mule_label="Unique Mule", placeholder="Find an item, type, or base (e.g. Harlequin Crest, ring, Archon Plate)",
        table_title="Every unique item",
        columns=["Item", "Group", "Base", "Type", "Size", "Req", "Tier", "Location"],
        items=uniques, plan=uniq_plan, display_name=lambda n: n, group_key="group", type_key="type",
        note=lambda i: i["tier"] or "",
    )

    for label, items, plan in (("set", sets, set_plan), ("unique", uniques, uniq_plan)):
        print(f"{len(items)} {label} items -> {len(plan)} mules")
        for m in plan:
            print(f"  {m['mule']:>2}: {m['summary']}  {m['cells_used']}")
    return [set_page, unique_page]
