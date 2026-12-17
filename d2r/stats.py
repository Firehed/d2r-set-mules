"""Item stats as readable lines, from the game's property codes.

The game data describes item stats as (property code, param, min, max). The
game's own description rules don't come through cleanly in the extracted
data, so each code gets its wording here. A code missing from this file
fails the build: add it to TEXT (or one of the special cases in `line`).

Wording follows the in-game tooltips, minus their capitalization quirks.
"""
from dataclasses import dataclass

# Codes that are different spellings of the same stat; merged before display.
SAME_STAT = {
    "cast1": "cast", "cast2": "cast", "cast3": "cast",
    "balance1": "balance", "balance2": "balance", "balance3": "balance",
    "move1": "move", "move2": "move", "move3": "move",
    "swing1": "swing", "swing2": "swing", "swing3": "swing",
}
# Codes that set several stats at once, expanded before merging so they add
# up with the single-stat versions (Ancients' Pledge + Ral, say).
EXPANDS = {
    "res-all": ["res-fire", "res-ltng", "res-cold", "res-pois"],
    "all-stats": ["str", "dex", "vit", "enr"],
    "dmg-elem": ["dmg-fire", "dmg-ltng", "dmg-cold"],
}
# ...and folded back into one line when every part ended up equal.
FOLDS = [
    (EXPANDS["res-all"], "All Resistances {+v}%"),
    (EXPANDS["all-stats"], "{+v} to All Attributes"),
]
# Codes whose param doesn't distinguish one stat from another (it's a
# duration), so they merge regardless of it.
PARAM_IS_DURATION = {"dmg-cold"}
# Codes kept for completeness of the data that have no effect to show.
# eternity-update is a property group (propertygroups.txt) that only applies
# in ladder season 16; Famine's ethereal is a leftover that doesn't show in game.
SILENT = {"eternity-update", "ethereal"}

# {v} is the value or range; {+v} adds a leading + to non-negative values.
TEXT = {
    "ac": "{+v} Defense",
    "ac%": "{+v}% Enhanced Defense",
    "ac-miss": "{+v} Defense vs. Missile",
    "ac-hth": "{+v} Defense vs. Melee",
    "abs-cold%": "Cold Absorb {+v}%",
    "abs-fire": "{+v} Fire Absorb",
    "abs-fire%": "Fire Absorb {+v}%",
    "abs-ltng%": "Lightning Absorb {+v}%",
    "abs-mag": "{+v} Magic Absorb",
    "allskills": "{+v} to All Skills",
    "att": "{+v} to Attack Rating",
    "att%": "{+v}% Bonus to Attack Rating",
    "att-demon": "{+v} to Attack Rating against Demons",
    "att-undead": "{+v} to Attack Rating against Undead",
    "balance": "{+v}% Faster Hit Recovery",
    "block": "{+v}% Increased Chance of Blocking",
    "block2": "{+v}% Faster Block Rate",
    "cast": "{+v}% Faster Cast Rate",
    "charge-noconsume": "{+v}% Chance for Finishing Moves to Not Consume Charges",
    "cheap": "Reduces All Vendor Prices {v}%",
    "crush": "{v}% Chance of Crushing Blow",
    "deadly": "{v}% Deadly Strike",
    "demon-heal": "{+v} Life after each Demon Kill",
    "dex": "{+v} to Dexterity",
    "dmg": "{+v} Damage",
    "dmg%": "{+v}% Enhanced Damage",
    "dmg-ac": "{v} to Monster Defense per Hit",
    "dmg-demon": "{+v}% Damage to Demons",
    "dmg-max": "{+v} to Maximum Damage",
    "dmg-min": "{+v} to Minimum Damage",
    "dmg-to-mana": "{v}% Damage Taken Goes to Mana",
    "dmg-undead": "{+v}% Damage to Undead",
    "ease": "Requirements {v}%",
    "enr": "{+v} to Energy",
    "explosivearrow": "Fires Explosive Arrows or Bolts",
    "extra-cold": "{+v}% to Cold Skill Damage",
    "extra-fire": "{+v}% to Fire Skill Damage",
    "extra-ltng": "{+v}% to Lightning Skill Damage",
    "extra-mag": "{+v}% to Magic Skill Damage",
    "extra-pois": "{+v}% to Poison Skill Damage",
    "fireskill": "{+v} to Fire Skills",
    "freeze": "Freezes Target {+v}",
    "gold%": "{+v}% Extra Gold from Monsters",
    "half-freeze": "Half Freeze Duration",
    "heal-kill": "{+v} Life after each Kill",
    "hp": "{+v} to Life",
    "hp%": "Increase Maximum Life {v}%",
    "ignore-ac": "Ignore Target's Defense",
    "indestruct": "Indestructible",
    "knock": "Knockback",
    "lifesteal": "{v}% Life Stolen per Hit",
    "light": "{+v} to Light Radius",
    "mag%": "{+v}% Better Chance of Getting Magic Items",
    "mana": "{+v} to Mana",
    "mana%": "Increase Maximum Mana {v}%",
    "mana-kill": "{+v} to Mana after each Kill",
    "manasteal": "{v}% Mana Stolen per Hit",
    "move": "{+v}% Faster Run/Walk",
    "nofreeze": "Cannot Be Frozen",
    "noheal": "Prevent Monster Heal",
    "openwounds": "{v}% Chance of Open Wounds",
    "pierce": "{+v}% Piercing Attack",
    "pierce-cold": "-{v}% to Enemy Cold Resistance",
    "pierce-fire": "-{v}% to Enemy Fire Resistance",
    "pierce-ltng": "-{v}% to Enemy Lightning Resistance",
    "pierce-pois": "-{v}% to Enemy Poison Resistance",
    "pierce-dmg": "-{v}% to Enemy Physical Resistance",
    "pierce-mag": "-{v}% to Enemy Magic Resistance",
    # Sunder charms; the value doesn't show in the tooltip.
    "pierce-immunity-cold": "Monster Cold Immunity is Sundered",
    "pierce-immunity-fire": "Monster Fire Immunity is Sundered",
    "pierce-immunity-light": "Monster Lightning Immunity is Sundered",
    "pierce-immunity-poison": "Monster Poison Immunity is Sundered",
    "pierce-immunity-damage": "Monster Physical Immunity is Sundered",
    "pierce-immunity-magic": "Monster Magic Immunity is Sundered",
    "red-dmg": "Damage Reduced by {v}",
    "red-dmg%": "Physical Damage Received Reduced by {v}%",
    "red-mag": "Magic Damage Reduced by {v}",
    "reduce-ac": "-{v}% Target Defense",
    "regen": "Replenish Life {+v}",
    "regen-mana": "Regenerate Mana {v}%",
    "res-cold": "Cold Resist {+v}%",
    "res-cold-max": "{+v}% to Maximum Cold Resist",
    "res-fire": "Fire Resist {+v}%",
    "res-fire-max": "{+v}% to Maximum Fire Resist",
    "res-ltng": "Lightning Resist {+v}%",
    "res-ltng-max": "{+v}% to Maximum Lightning Resist",
    "res-mag": "Magic Resist {+v}%",
    "res-pois": "Poison Resist {+v}%",
    "res-pois-len": "Poison Length Reduced by {v}%",
    "res-pois-max": "{+v}% to Maximum Poison Resist",
    "rip": "Slain Monsters Rest in Peace",
    "levelreq": "{+v} to Required Level",
    "slow": "Slows Target by {v}%",
    "sock": "{v} Sockets",
    "stam": "{+v} Maximum Stamina",
    "stamdrain": "{+v}% Slower Stamina Drain",
    "str": "{+v} to Strength",
    "stupidity": "Hit Blinds Target {+v}",
    "swing": "{+v}% Increased Attack Speed",
    "thorns": "Attacker Takes Damage of {v}",
    "vit": "{+v} to Vitality",
}
# Wording for negative values where the game words them differently; {v} is
# the value without its sign.
NEGATIVE = {
    "red-dmg%": "Physical Damage Received Increased by {v}%",
}
# Per-level stats: the param (or min..max) is eighths of a point per level.
PER_LEVEL = {
    "ac/lvl": "{+v} Defense per Character Level",
    "deadly/lvl": "{v}% Deadly Strike per Character Level",
    "dmg-dem/lvl": "{+v}% Damage to Demons per Character Level",
    "gold%/lvl": "{+v}% Extra Gold from Monsters per Character Level",
    "hp/lvl": "{+v} to Life per Character Level",
    "mag%/lvl": "{+v}% Better Chance of Getting Magic Items per Character Level",
    "mana/lvl": "{+v} to Mana per Character Level",
    "str/lvl": "{+v} to Strength per Character Level",
    "vit/lvl": "{+v} to Vitality per Character Level",
}
# Skill triggers: min is the chance, max the skill level.
TRIGGERS = {
    "att-skill": "on attack",
    "hit-skill": "on striking",
    "gethit-skill": "when struck",
    "kill-skill": "when you kill an enemy",
    "death-skill": "when you die",
    "levelup-skill": "when you level up",
}
ADDS_DAMAGE = {"dmg-fire": "Fire", "dmg-ltng": "Lightning", "dmg-cold": "Cold", "dmg-mag": "Magic"}
CLASS_CODES = ["ama", "sor", "nec", "pal", "bar", "dru", "ass", "war"]  # game order
CLASS_NAMES = {
    "ama": "Amazon", "sor": "Sorceress", "nec": "Necromancer", "pal": "Paladin",
    "bar": "Barbarian", "dru": "Druid", "ass": "Assassin", "war": "Warlock",
}
# Skill tab names that already read as a plural don't get "Skills" added:
# "+2 to Offensive Auras", but "+3 to Bow and Crossbow Skills".
PLURAL_TABS = ("Arts", "Auras", "Curses", "Disciplines", "Masteries", "Skills", "Spells", "Traps", "Warcries")
CLASS_STRING_PREFIX = {"ama": "Am", "sor": "So", "nec": "Ne", "pal": "Pa", "bar": "Ba", "dru": "Dr", "ass": "As", "war": "Wa"}

# Display order where the stat has no priority of its own in itemstatcost.
PRIORITY_STAT = {
    "dmg%": "item_maxdamage_percent", "dmg-min": "mindamage", "dmg-max": "maxdamage",
    "indestruct": "item_indesctructible",
    "cast": "item_fastercastrate", "balance": "item_fastergethitrate",
    "move": "item_fastermovevelocity", "swing": "item_fasterattackrate",
}


@dataclass
class Prop:
    code: str
    param: object
    lo: int
    hi: int


def num(x):
    """8 -> "8", 0.375 -> "0.375"."""
    return f"{x:g}"


def value(lo, hi, signed):
    text = num(lo) if lo == hi else f"{num(lo)}–{num(hi)}"
    return f"+{text}" if signed and lo >= 0 else text


def fill(template, lo, hi):
    return template.replace("{+v}", value(lo, hi, True)).replace("{v}", value(lo, hi, False))


class StatText:
    def __init__(self, game):
        self.game = game
        self.properties = game.file("properties.json")
        self.itemstatcost = game.file("itemstatcost.json")
        skills = [s for s in game.file("skills.json").values() if s.get("skill")]
        self.skill_by_name = {s["skill"].lower(): s for s in skills}
        self.skill_by_id = {s["*Id"]: s for s in skills}
        self.skilldesc = {d["skilldesc"]: d for d in game.file("skilldesc.json").values() if d.get("skilldesc")}
        self.monster_by_index = {m["*hcIdx"]: m for m in game.file("monstats.json").values() if "*hcIdx" in m}

    # --- Lookups --------------------------------------------------------------

    def skill(self, param):
        s = self.skill_by_id[param] if isinstance(param, int) else self.skill_by_name[param.lower()]
        return s

    def skill_name(self, param):
        s = self.skill(param)
        return self.game.text(self.skilldesc[s["skilldesc"]]["str name"], s["skill"])

    def skill_tab(self, param):
        cls = CLASS_CODES[param // 3]
        # The strings number each class's tabs in reverse of the param order.
        tab = self.game.text(f"SkillCategory{CLASS_STRING_PREFIX[cls]}{3 - param % 3}")
        return (tab if tab.endswith(PLURAL_TABS) else f"{tab} Skills"), CLASS_NAMES[cls]

    def priority(self, code):
        stat = PRIORITY_STAT.get(code) or self.properties.get(code, {}).get("stat1")
        return self.itemstatcost.get(stat, {}).get("descpriority", 0)

    # --- Lines ----------------------------------------------------------------

    def line(self, p):
        c = p.code
        if c in NEGATIVE and p.hi < 0:
            return fill(NEGATIVE[c], -p.hi, -p.lo)
        if c in TEXT:
            return fill(TEXT[c], p.lo, p.hi)
        if c in PER_LEVEL:
            lo, hi = (p.param, p.param) if p.param is not None else (p.lo, p.hi)
            return fill(PER_LEVEL[c], lo / 8, hi / 8)
        if c in ADDS_DAMAGE:
            return f"Adds {value(p.lo, p.hi, False)} {ADDS_DAMAGE[c]} Damage"
        if c == "dmg-pois":
            frames = p.param
            seconds = num(round(frames / 25, 1))
            lo, hi = round(p.lo * frames / 256), round(p.hi * frames / 256)
            return f"{value(lo, hi, True)} Poison Damage over {seconds} Seconds"
        if c in CLASS_NAMES:
            return f"{value(p.lo, p.hi, True)} to {CLASS_NAMES[c]} Skill Levels"
        if c == "skill":
            cls = CLASS_NAMES.get(self.skill(p.param).get("charclass"))
            only = f" ({cls} Only)" if cls else ""
            return f"{value(p.lo, p.hi, True)} to {self.skill_name(p.param)}{only}"
        if c == "oskill":
            return f"{value(p.lo, p.hi, True)} to {self.skill_name(p.param)}"
        if c == "skilltab":
            tab, cls = self.skill_tab(p.param)
            return f"{value(p.lo, p.hi, True)} to {tab} ({cls} Only)"
        if c == "aura":
            return f"Level {value(p.lo, p.hi, False)} {self.skill_name(p.param)} Aura When Equipped"
        if c in TRIGGERS:
            return f"{p.lo}% Chance to Cast Level {p.hi} {self.skill_name(p.param)} {TRIGGERS[c]}"
        if c == "charged":
            return f"Level {p.hi} {self.skill_name(p.param)} ({p.lo} Charges)"
        if c == "howl":  # stored in 128ths
            return f"Hit Causes Monster to Flee {value(round(p.lo * 100 / 128), round(p.hi * 100 / 128), False)}%"
        if c == "rep-dur":
            return f"Repairs 1 Durability in {num(100 / p.param)} Seconds"
        if c == "reanimate":
            monster = self.monster_by_index[p.param]
            return f"{value(p.lo, p.hi, False)}% Reanimate as: {self.game.text(monster['NameStr'])}"
        raise SystemExit(f"No wording for stat {c!r}: add it to d2r/stats.py")

    def describe(self, props):
        """Merge props that are the same stat and return their lines, in the
        game's display order."""
        merged = {}
        for p in props:
            if p.code in SILENT:
                continue
            for code in EXPANDS.get(p.code, [p.code]):
                code = SAME_STAT.get(code, code)
                key = (code, None if code in PARAM_IS_DURATION else p.param)
                if key in merged:
                    m = merged[key]
                    m.lo, m.hi = m.lo + p.lo, m.hi + p.hi
                else:
                    merged[key] = Prop(code, p.param, p.lo, p.hi)

        # Bonuses that cancel out (Malice's -1 light radius and El's +1) aren't shown.
        merged = {k: m for k, m in merged.items() if not (m.lo == m.hi == 0)}

        lines = []  # (priority, text)
        for codes, template in FOLDS:
            parts = [merged.get((c, None)) for c in codes]
            if all(parts) and len({(x.lo, x.hi) for x in parts}) == 1:
                for c in codes:
                    del merged[(c, None)]
                lines.append((self.priority(codes[0]), fill(template, parts[0].lo, parts[0].hi)))
        lines += [(self.priority(p.code), self.line(p)) for p in merged.values()]
        lines.sort(key=lambda x: -x[0])
        return [text for _, text in lines]
