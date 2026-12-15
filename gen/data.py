"""Loads data/game-data.json and data/rules-config.json for the card generator.

Every card value comes from those two files. The rules sentences printed on the
cards (player aid, wet-ground footer, forwarder note, mill quota line) are
built here from rules-config.json, so a rule change also updates the cards.
"""
import json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load(name):
    path = os.path.join(ROOT, "data", name)
    try:
        return json.load(open(path, encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"data/{name} has a punctuation mistake on line {e.lineno}, column {e.colno}: {e.msg}.\n"
                         "Look for a missing comma or quote just before that spot (or an extra comma before a } or ]).")


GAME = load("game-data.json")
RULES = load("rules-config.json")

WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def word(n):
    return WORDS.get(n, str(n))


def money(n):
    """10 -> $10k, 0.5 -> $0.5k"""
    return f"${n:g}k"


def output(x):
    return {1: "full", 0.5: "½"}.get(x, f"{x:g}×")


def rep_loss(n):
    return f"−{n} reputation"


def wet_ground_rule():
    """Footer of weather cards that shut ground down."""
    w = RULES["wetGround"]
    text = f"Work anyway at {output(w['output'])} output for {rep_loss(w['reputationLoss'])}."
    if w["forwarderOutput"] != w["output"] or w["forwarderReputationLoss"] != w["reputationLoss"]:
        text += f" Forwarders work at {output(w['forwarderOutput'])} output"
        if w["forwarderReputationLoss"] != w["reputationLoss"]:
            text += f" for {rep_loss(w['forwarderReputationLoss'])}" if w["forwarderReputationLoss"] else " with no reputation loss"
        text += "."
    return text


def forwarder_wet_ground():
    """Middle of the forwarder card note."""
    w = RULES["wetGround"]
    loss = f"still {rep_loss(w['forwarderReputationLoss'])}" if w["forwarderReputationLoss"] else "no reputation loss"
    return f"works shut-down ground at {output(w['forwarderOutput'])} output ({loss})"


def fill(text):
    """Replace {placeholders} in card text with rules sentences."""
    return text.replace("{wetGroundRule}", wet_ground_rule()).replace("{forwarderWetGround}", forwarder_wet_ground())


def hardwood_mills_text():
    m = RULES["millsByPlayerCount"]
    two, more = m["2"]["hardwood"], m["4"]["hardwood"]
    return f"2 players use {word(two)} hardwood mill{'s' if two != 1 else ''}; 3–4 players use {word(more)}."


def mills_header_note():
    m = RULES["millsByPlayerCount"]
    return (f"2 players: {m['2']['hardwood']} hardwood + {m['2']['softwood']} softwood · "
            f"3–4 players: {m['4']['hardwood']} hardwood + {m['4']['softwood']} softwood")
