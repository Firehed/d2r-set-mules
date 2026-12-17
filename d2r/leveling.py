"""The leveling page: where to level at each character level.

Built from transcribed/xp_table.json, the share of experience a character
keeps in each act at each level (a community table, typed in by hand).
"""
import json

from .gamedata import load
from .site import Page, template

GOOD = 85         # % kept that counts as on-level
TIE = 0.05        # acts paying within this of the best per kill count as equal
PUSH_KEPT = 50    # a harder act worth suggesting keeps at least this %...
PUSH_GAIN = 1.5   # ...and pays at least this many times as much per kill
DIFFICULTIES = ["Normal", "Nightmare", "Hell"]


class Table:
    def __init__(self, raw):
        self.acts = raw["acts"]
        self.names = [f"{a['difficulty']} Act {a['act']}" for a in self.acts]
        # The table has a row for the level cap, but nothing is gained there.
        self.cap = len(raw["kept"])
        self.top = self.cap - 1
        self._kept = raw["kept"]
        self.penalty_from = raw["penalty_from"]
        self._penalty = raw["penalty"]

    def kept(self, level, act):
        return self._kept[level - 1][act]

    def per_kill(self, level, act):
        return self.acts[act]["base"] * self.kept(level, act) / 100

    def penalty(self, level):
        """% of all experience kept at this level, wherever you are."""
        return 100 if level < self.penalty_from else self._penalty[level - self.penalty_from]

    def pick(self, level):
        """Among acts that keep GOOD%, the hardest one paying within TIE of the
        best per kill (Hell Acts 2-5 are near-equal, so this keeps the route
        steady). When none keep GOOD%, the act that keeps the most."""
        acts = range(len(self.acts))
        good = [a for a in acts if self.kept(level, a) >= GOOD]
        if not good:
            return max(acts, key=lambda a: self.kept(level, a))
        best = max(self.per_kill(level, a) for a in good)
        return max(a for a in good if self.per_kill(level, a) >= (1 - TIE) * best)

    def push(self, level, act):
        """A harder act that still keeps PUSH_KEPT% and pays PUSH_GAIN× as much per kill."""
        harder = [b for b in range(act + 1, len(self.acts))
                  if self.kept(level, b) >= PUSH_KEPT and self.per_kill(level, b) >= PUSH_GAIN * self.per_kill(level, act)]
        return max(harder, key=lambda b: self.per_kill(level, b)) if harder else None


def route(table):
    """Consecutive levels with the same pick, as dicts with act/from/to/good."""
    bands = []
    for level in range(1, table.top + 1):
        act = table.pick(level)
        good = table.kept(level, act) >= GOOD
        if bands and bands[-1]["act"] == act and bands[-1]["good"] == good:
            bands[-1]["to"] = level
        else:
            bands.append({"act": act, "from": level, "to": level, "good": good})
    # Below-GOOD stretches only get their own row once nothing ahead reaches
    # GOOD (the 90s); earlier ones are just the edges of an act's range.
    i = len(bands) - 1
    while i > 0:
        prev, cur = bands[i - 1], bands[i]
        if prev["act"] == cur["act"] and any(b["good"] for b in bands[i + 1:]):
            prev["to"], prev["good"] = cur["to"], prev["good"] or cur["good"]
            del bands[i]
        i -= 1
    for i, b in enumerate(bands):
        b["good"] = b["good"] or any(x["good"] for x in bands[i + 1:])
    return bands


def fmt(n):
    if n >= 10000:
        return f"{round(n / 1000)}k"
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return f"{round(n)}"


def span(lo, hi, unit=""):
    return f"{lo}{unit}" if lo == hi else f"{lo}–{hi}{unit}"


def route_rows(table, bands):
    rows = []
    for i, b in enumerate(bands):
        levels = range(b["from"], b["to"] + 1)
        kept = [table.kept(l, b["act"]) for l in levels]
        per_kill = [table.per_kill(l, b["act"]) for l in levels]
        new_difficulty = i > 0 and table.acts[bands[i - 1]["act"]]["difficulty"] != table.acts[b["act"]]["difficulty"]
        classes = " ".join(c for c in ("group-start" if new_difficulty else "", "" if b["good"] else "weak") if c)
        note = "" if b["good"] else ' <span class="muted">· nothing better</span>'
        pk = fmt(min(per_kill)) if fmt(min(per_kill)) == fmt(max(per_kill)) else f"{fmt(min(per_kill))}–{fmt(max(per_kill))}"
        rows.append(
            f'<tr class="{classes}" data-from="{b["from"]}" data-to="{b["to"]}">'
            f'<td class="num">{span(b["from"], b["to"])}</td><td>{table.names[b["act"]]}{note}</td>'
            f'<td class="num r">{span(min(kept), max(kept), "%")}</td><td class="num r">{pk}</td></tr>')
    return "".join(rows)


def chart(table, bands):
    """Grid rows: 1 ticks, then each difficulty's five acts with a gap row
    between difficulties, then ticks. Columns: difficulty, act, levels."""
    row_of = [2 + a + a // 5 for a in range(len(table.acts))]
    last_row = row_of[-1] + 1
    col = lambda level: level + 2
    at = lambda r, c: f"grid-area:{r}/{c}/{r + 1}/{c + 1}"
    picks = {l: table.pick(l) for l in range(1, table.top + 1)}
    parts = []
    for a, act in enumerate(table.acts):
        if act["act"] == 1:
            parts.append(f'<div class="dl" style="{at(row_of[a], 1)}">{act["difficulty"]}</div>')
        parts.append(f'<div class="al" style="{at(row_of[a], 2)}">A{act["act"]}</div>')
        for l in range(1, table.top + 1):
            shade = max(0, (table.kept(l, a) - 5) / 95 * 100)
            route_cls = " route" if picks[l] == a else ""
            parts.append(f'<div class="c{route_cls}" style="{at(row_of[a], col(l))};--p:{shade:.0f}%"></div>')
    for l in [1, *range(10, table.top, 10), table.top]:
        for r, cls in ((1, "tick top"), (last_row, "tick")):
            parts.append(f'<div class="{cls}" data-level="{l}" style="{at(r, col(l))}">{l}</div>')
        if l % 10 == 0:
            parts.append(f'<div class="vl" style="grid-area:2/{col(l)}/{last_row}/{col(l) + 1}"></div>')
    template_rows = "22px " + " 6px ".join(["repeat(5, 22px)"] * len(DIFFICULTIES)) + " 22px"
    style = f"grid-template-columns:auto auto repeat({table.top}, minmax(2px, 1fr));grid-template-rows:{template_rows}"
    return f'<div class="heat-grid" id="heat" style="{style}" role="img" aria-label="Experience kept per act at each character level">{"".join(parts)}</div>'


def level_data(table, bands):
    """What the level picker needs, per level 1..top."""
    band_of = {l: i for i, b in enumerate(bands) for l in range(b["from"], b["to"] + 1)}
    levels = []
    for l in range(1, table.top + 1):
        act = table.pick(l)
        nxt = bands[band_of[l] + 1] if band_of[l] + 1 < len(bands) else None
        push = table.push(l, act)
        levels.append({
            "act": act,
            "penalty": table.penalty(l),
            "next": {"act": nxt["act"], "from": nxt["from"]} if nxt else None,
            "push": {"act": push, "gain": round(table.per_kill(l, push) / table.per_kill(l, act), 1)} if push is not None else None,
        })
    return {
        "names": table.names,
        "cap": table.cap,
        "penaltyFrom": table.penalty_from,
        "kept": [[table.kept(l, a) for a in range(len(table.acts))] for l in range(1, table.top + 1)],
        "perKill": [[round(table.per_kill(l, a)) for a in range(len(table.acts))] for l in range(1, table.top + 1)],
        "levels": levels,
    }


def build(path):
    table = Table(load(path))
    bands = route(table)
    data = json.dumps(level_data(table, bands), separators=(",", ":")).replace("</", "<\\/")
    body = template(
        "leveling.html",
        good=GOOD,
        cap=table.cap,
        route=route_rows(table, bands),
        chart=chart(table, bands),
        data=data,
    )
    return Page(
        file="leveling.html", section="Leveling", label="Where to Level", title="Where to Level", theme="leveling",
        lede=f"Go to the hardest act where you still keep at least {GOOD}% of the monsters' experience. Its monsters "
             "are about your level, so it's as safe as it is rewarding. If that's too slow or too dangerous, drop back an act.",
        body=body, styles=["leveling.css"], scripts=["leveling.js"],
    )
