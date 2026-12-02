"""
Meloza Play — Verified Puzzle Engine (ClueGrid, CrownGrid, PicGrid)

Every generated puzzle across all three games is exhaustively verified by a
mathematical solver to guarantee EXACTLY ONE unique valid solution.
"""

from __future__ import annotations
import itertools
import json
import random
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Any, Optional


# ============================================================================
# 1. CLUEGRID — Murdle-style Whodunit Logic Grid Mystery Generator & Solver
# ============================================================================

THEMES = [
    {
        "id": "victorian-manor",
        "setting": "Ashford Manor",
        "genre": "Victorian Manor Mystery",
        "hook": "A thunderstorm cut the telegraph wires at Ashford Manor just as the heir's ruby vanished.",
        "suspects": [
            ("Baroness Vance", "🎩", "Collector of rare clocks and older grudges"),
            ("Inspector Sterling", "🕵️", "Retired Scotland Yard sleuth with muddy boots"),
            ("Chef Moreau", "👨‍🍳", "Perfectionist pastry chef guarding a secret recipe"),
            ("Dr. Holloway", "🩺", "Family physician who arrived an hour too early"),
            ("Lady Marigold", "💐", "Botanist who knows every toxic petal in the estate"),
            ("Archivist Finch", "📜", "Keeper of dusty wills and locked ledgers"),
        ],
        "items": [
            ("Brass Candlestick", "🕯️"),
            ("Velvet Dagger", "🗡️"),
            ("Poisoned Earl Grey", "🍵"),
            ("Skeleton Key", "🗝️"),
            ("Silver Pocketwatch", "⏱️"),
            ("Wax-Sealed Letter", "✉️"),
        ],
        "locations": [
            ("Glass Conservatory", "🌿"),
            ("Clocktower Study", "🕰️"),
            ("Wine Cellar", "🍷"),
            ("Velvet Library", "📚"),
            ("Moonlit Parlor", "🌙"),
            ("Billiard Room", "🎱"),
        ],
    },
    {
        "id": "midnight-express",
        "setting": "The Midnight Continental Express",
        "genre": "Sleeper Train Whodunit",
        "hook": "Between Zurich and Venice, the snowbound express stopped—and the diplomat's cipher case disappeared.",
        "suspects": [
            ("Countess Orlova", "🧣", "Former opera star traveling under an alias"),
            ("Conductor Emil", "🚂", "Knows every compartment lock by sound"),
            ("Journalist Clara", "🗞️", "Chasing the scoop of the decade"),
            ("Professor Lind", "👓", "Linguist carrying three identical suitcases"),
            ("Magician Matteo", "🃏", "Sleight-of-hand artist on a European tour"),
            ("Diplomat Sato", "💼", "Never lets his briefcase out of sight—until tonight"),
        ],
        "items": [
            ("Cipher Notebook", "📓"),
            ("Crystal Decanter", "🥂"),
            ("Brass Whistle", "🔔"),
            ("Silk Scarf", "🎀"),
            ("Fountain Pen", "✒️"),
            ("Gold Ticket Punch", "🎫"),
        ],
        "locations": [
            ("Dining Car", "🍽️"),
            ("Sleeper Berth 4", "🛏️"),
            ("Observation Lounge", "🌌"),
            ("Luggage Van", "🧳"),
            ("Caboose Balcony", "❄️"),
            ("Tea Pantry", "🫖"),
        ],
    },
    {
        "id": "grand-museum",
        "setting": "The Lumière Art Museum",
        "genre": "Midnight Museum Heist",
        "hook": "After the gala lights dimmed, the silent alarm tripped—and the Starlight Brooch was swapped for a replica.",
        "suspects": [
            ("Curator Elena", "🖼️", "Designed the gallery's laser grid herself"),
            ("Restorer Jules", "🎨", "Can match any Renaissance pigment by eye"),
            ("Guard Marcus", "🔦", "Claims he heard footsteps near the marble stairs"),
            ("Patron Vivian", "💎", "Bid twice on the brooch last autumn and lost"),
            ("Sculptor Theo", "🗿", "Stayed late sketching classical busts"),
            ("Dealer Nadia", "🕶️", "Knows every private vault in Geneva"),
        ],
        "items": [
            ("UV Flashlight", "🔦"),
            ("Glass Cutter", "💠"),
            ("Forged Passcard", "🪪"),
            ("White Gloves", "🧤"),
            ("Blueprint Tube", "📐"),
            ("Miniature Camera", "📷"),
        ],
        "locations": [
            ("Marble Rotunda", "🏛️"),
            ("Impressionist Wing", "🌅"),
            ("Restoration Lab", "🧪"),
            ("Sculpture Courtyard", "🌿"),
            ("Security Booth", "🖥️"),
            ("Rooftop Skylight", "✨"),
        ],
    },
    {
        "id": "cozy-bookshop",
        "setting": "Thistle & Ink Bookshop Café",
        "genre": "Cozy Bookshop Caper",
        "hook": "Right before Sunday story hour, the signed first-edition fairy tale vanished from the oak display case.",
        "suspects": [
            ("Barista Milo", "☕", "Steams oat milk while memorizing customer habits"),
            ("Poet Juniper", "🪶", "Writes haikus on café napkins every morning"),
            ("Collector Arthur", "🧐", "Has searched twenty years for this exact edition"),
            ("Baker Penny", "🥐", "Always smells faintly of cardamom and cinnamon"),
            ("Cat-Sitter Nora", "🐈", "Brought the shop's tabby back from the garden"),
            ("Illustrator Leo", "✏️", "Never goes anywhere without charcoal pencils"),
        ],
        "items": [
            ("Tasseled Bookmark", "🔖"),
            ("Cinnamon Scone Tin", "🥮"),
            ("Brass Magnifier", "🔍"),
            ("Leather Satchel", "👜"),
            ("Vintage Stamp", "📮"),
            ("Espresso Spoon", "🥄"),
        ],
        "locations": [
            ("Spiral Loft", "🪜"),
            ("Fireplace Nook", "🔥"),
            ("Espresso Bar", "☕"),
            ("Rare Folio Alcove", "📖"),
            ("Rainy Window Seat", "🌧️"),
            ("Courtyard Bench", "🪴"),
        ],
    },
    {
        "id": "alpine-chalet",
        "setting": "Edelweiss Peak Chalet",
        "genre": "Snowbound Chalet Mystery",
        "hook": "An avalanche sealed the mountain road, and by morning the vintage ski-club trophy had disappeared.",
        "suspects": [
            ("Guide Lukas", "⛷️", "Knows every blizzard trail on the ridge"),
            ("Pianist Sofia", "🎹", "Played Debussy until midnight in the lodge"),
            ("Watchmaker Hans", "⚙️", "Keeps atomic time in his vest pocket"),
            ("Botanist Astrid", "🌲", "Presses alpine wildflowers between diary pages"),
            ("Chef Bruno", "🧀", "Guards the fondue cellar like a fortress"),
            ("Photographer Mei", "📸", "Snapped candid shots all evening"),
        ],
        "items": [
            ("Ice Axe", "⛏️"),
            ("Copper Thermos", "🫖"),
            ("Wool Mittens", "🧤"),
            ("Brass Compass", "🧭"),
            ("Snow Goggles", "🥽"),
            ("Pinewood Flute", "🎶"),
        ],
        "locations": [
            ("Hearth Lounge", "🪵"),
            ("Ski Locker Room", "🎿"),
            ("Cedar Sauna", "♨️"),
            ("Observatory Deck", "🏔️"),
            ("Cheese Cellar", "🧀"),
            ("Bell Tower", "🔔"),
        ],
    },
    {
        "id": "ocean-liner",
        "setting": "SS Aurelia Transatlantic Liner",
        "genre": "Art Deco Ocean Cruise Mystery",
        "hook": "Three hundred miles off Lisbon, the captain's brass sextant vanished during the jazz masquerade.",
        "suspects": [
            ("Captain Vance", "⚓", "Has crossed the Atlantic forty-two times"),
            ("Jazz Singer Ruby", "🎷", "Left the stage right before the encore"),
            ("Cartographer Owen", "🗺️", "Draws constellations on cocktail menus"),
            ("Heiress Camille", "👒", "Travels with six steamer trunks"),
            ("Steward Mateo", "🛎️", "Hears every whispered rumor on Deck B"),
            ("Inventor Ada", "💡", "Testing a new marine chronometer"),
        ],
        "items": [
            ("Brass Spyglass", "🔭"),
            ("Pearl Cufflink", "⚪"),
            ("Velvet Mask", "🎭"),
            ("Signal Lantern", "🏮"),
            ("Chart Roll", "🗺️"),
            ("Champagne Flute", "🥂"),
        ],
        "locations": [
            ("Grand Ballroom", "💃"),
            ("Bridge Deck", "🚢"),
            ("Promenade Rail", "🌊"),
            ("Jazz Cabaret", "🎵"),
            ("Radio Cabin", "📻"),
            ("Stateroom 12", "🚪"),
        ],
    },
    {
        "id": "observatory-gala",
        "setting": "Celestia Hill Observatory",
        "genre": "Starlight Eclipse Mystery",
        "hook": "During the three-minute lunar eclipse, someone took the rare meteorite fragment from the dome.",
        "suspects": [
            ("Astronomer Dr. Nova", "🔭", "Mapped three comets before age thirty"),
            ("Clockmaker Gideon", "⏳", "Calibrates the dome's equatorial drive"),
            ("Student Priya", "🪐", "Was logging telescope timestamps all night"),
            ("Sponsor Richard", "🥂", "Funded the new mirror—and wants credit"),
            ("Archivist Simone", "📚", "Catalogs antique star atlases"),
            ("Technician Kenji", "🔧", "Repaired the roof shutter at dusk"),
        ],
        "items": [
            ("Star Chart", "✨"),
            ("Quartz Prism", "💎"),
            ("Red-Light Torch", "🔴"),
            ("Brass Caliper", "📏"),
            ("Velvet Pouch", "👛"),
            ("Logbook", "📘"),
        ],
        "locations": [
            ("Telescope Dome", "🌌"),
            ("Darkroom", "🎞️"),
            ("Map Rotunda", "🧭"),
            ("Tea Terrace", "🍵"),
            ("Pendulum Hall", "🕰️"),
            ("Optics Vault", "🔐"),
        ],
    },
    {
        "id": "botanical-glasshouse",
        "setting": "Kew-Style Moon Orchid Glasshouse",
        "genre": "Botanical Garden Mystery",
        "hook": "On the eve of the Royal Bloom Show, the priceless Moon Orchid disappeared without a single broken pane.",
        "suspects": [
            ("Head Gardener Iris", "🌺", "Knows every soil mix by scent"),
            ("Perfumer Henri", "🧴", "Dreamed of distilling the orchid's aroma"),
            ("Painter Clara", "🎨", "Spent hours sketching petals in watercolor"),
            ("Entomologist Sam", "🦋", "Chases nocturnal moths with a silk net"),
            ("Beekeeper Tessa", "🐝", "Tends the rooftop hives at dawn"),
            ("Tea Master Wu", "🍃", "Breeds rare mountain oolong cultivars"),
        ],
        "items": [
            ("Copper Watering Can", "🚿"),
            ("Pruning Shears", "✂️"),
            ("Glass Bell Jar", "🫙"),
            ("Silk Moth Net", "🦋"),
            ("Seed Packet", "🌱"),
            ("Porcelain Teapot", "🫖"),
        ],
        "locations": [
            ("Fern Pavilion", "🌿"),
            ("Orchid Conservatory", "🌸"),
            ("Potting Shed", "🪴"),
            ("Koi Courtyard", "🐟"),
            ("Herbarium Loft", "🍂"),
            ("Honey Terrace", "🍯"),
        ],
    },
]

CLUEGRID_CASE_TITLES = [
    "The Whisper in the Glasshouse",
    "Midnight on Sleeper Car Four",
    "The Vanishing Starlight Brooch",
    "A Missing First Edition",
    "Footprints in the Alpine Snow",
    "The Brass Sextant Caper",
    "Three Minutes of Eclipse",
    "The Moon Orchid Disappearance",
    "Tea Leaves & Alibis",
    "The Clocktower Confessions",
    "A Cipher Before Venice",
    "Shadows in the Marble Rotunda",
    "Cardamom, Rain, and a Lost Folio",
    "The Avalanche Trophy",
    "Jazz at Twelve Knots",
    "The Meteorite in the Dome",
    "Petals on the Potting Bench",
    "The Candlestick That Never Burned",
    "A Ticket Punched Twice",
    "The Forged Passcard",
    "The Cat-Sitter's Clue",
    "The Watchmaker's Silent Minute",
    "Velvet Masks on Deck B",
    "Red Light in the Darkroom",
    "The Poisoned Teapot Affair",
    "The Heir's Secret Ledger",
    "Snowfall at the Dining Car",
    "The Impressionist Alibi",
    "Rain Against the Bookshop Pane",
    "Fondue & False Witnesses",
    "Constellations on a Napkin",
    "The Pendulum Stopped at Nine",
    "The Bell Jar Switch",
    "Secrets Behind the Billiard Table",
    "The Luggage Van Enigma",
    "Skylight Over the Courtyard",
    "The Tasseled Bookmark Trail",
    "The Cedar Sauna Disappearance",
    "Radio Silence off Lisbon",
    "Prisms in the Optics Vault",
    "Moths in the Fern Pavilion",
    "The Wax-Sealed Warning",
    "The Conductor's Golden Key",
    "Blueprint of a Quiet Theft",
    "Espresso Before Closing Time",
    "The Compass Pointed South",
    "Champagne at the Bridge Rail",
    "The Star Atlas Page Thirteen",
    "Honey on the Herbarium Stairs",
    "The Retired Sleuth's Mistake",
    "An Opera Star's Suitcase",
    "Charcoal Dust on the Marble",
    "Haikus Left in the Loft",
    "Echoes from the Bell Tower",
    "The Inventor's Chronometer",
    "Timestamps of a Shadow",
    "Watercolor by Moonlight",
    "The Skeleton Key Returns",
    "Last Call in the Observation Lounge",
    "The Final Curtain at Lumière",
]


def _all_cluegrid_states(n: int) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    """Return all (item_perm, loc_perm) states where suspect s has item=item_perm[s], loc=loc_perm[s]."""
    perms = list(itertools.permutations(range(n)))
    return [(ip, lp) for ip in perms for lp in perms]


def _eval_clue(clue: Dict[str, Any], state: Tuple[Tuple[int, ...], Tuple[int, ...]]) -> bool:
    ip, lp = state
    t = clue["type"]
    if t == "s_i_eq":
        return ip[clue["s"]] == clue["i"]
    if t == "s_i_neq":
        return ip[clue["s"]] != clue["i"]
    if t == "s_l_eq":
        return lp[clue["s"]] == clue["l"]
    if t == "s_l_neq":
        return lp[clue["s"]] != clue["l"]
    if t == "i_l_eq":
        s = ip.index(clue["i"])
        return lp[s] == clue["l"]
    if t == "i_l_neq":
        s = ip.index(clue["i"])
        return lp[s] != clue["l"]
    if t == "s_in_two_l":
        return lp[clue["s"]] in (clue["l1"], clue["l2"])
    if t == "s_in_two_i":
        return ip[clue["s"]] in (clue["i1"], clue["i2"])
    if t == "either_si_or_il":
        c1 = ip[clue["s"]] == clue["i"]
        c2 = lp[ip.index(clue["i2"])] == clue["l"]
        return c1 != c2  # exclusive OR
    if t == "if_sl_then_si":
        # Actually stronger: "The person in location l was NOT s2 and carried i" -> keep clean biconditional/implication
        return (lp[clue["s"]] != clue["l"]) or (ip[clue["s"]] == clue["i"])
    if t == "same_not_s":
        # The person with item i was in location l, and it was NOT suspect s
        holder = ip.index(clue["i"])
        return lp[holder] == clue["l"] and holder != clue["s"]
    raise ValueError(f"Unknown clue type: {t}")


def _format_clue_text(
    clue: Dict[str, Any],
    suspects: List[Tuple[str, str, str]],
    items: List[Tuple[str, str]],
    locations: List[Tuple[str, str]],
    rng: random.Random,
) -> str:
    s_name = lambda idx: suspects[idx][0]
    i_name = lambda idx: f"the {items[idx][0]}"
    l_name = lambda idx: f"the {locations[idx][0]}"
    t = clue["type"]

    if t == "s_i_eq":
        templates = [
            f"{s_name(clue['s'])} was seen holding {i_name(clue['i'])}.",
            f"Witnesses confirmed {s_name(clue['s'])} brought {i_name(clue['i'])}.",
            f"{s_name(clue['s'])} never parted with {i_name(clue['i'])} all evening.",
        ]
        return rng.choice(templates)
    if t == "s_i_neq":
        templates = [
            f"{s_name(clue['s'])} had nothing to do with {i_name(clue['i'])}.",
            f"Fingerprints proved {s_name(clue['s'])} never touched {i_name(clue['i'])}.",
            f"{s_name(clue['s'])} was not carrying {i_name(clue['i'])}.",
        ]
        return rng.choice(templates)
    if t == "s_l_eq":
        templates = [
            f"{s_name(clue['s'])} spent the crucial hour inside {l_name(clue['l'])}.",
            f"The logbook places {s_name(clue['s'])} directly in {l_name(clue['l'])}.",
        ]
        return rng.choice(templates)
    if t == "s_l_neq":
        templates = [
            f"{s_name(clue['s'])} never stepped foot inside {l_name(clue['l'])}.",
            f"An airtight alibi rules {s_name(clue['s'])} out of {l_name(clue['l'])}.",
            f"{s_name(clue['s'])} was nowhere near {l_name(clue['l'])}.",
        ]
        return rng.choice(templates)
    if t == "i_l_eq":
        templates = [
            f"Whoever carried {i_name(clue['i'])} was spotted in {l_name(clue['l'])}.",
            f"Traces of {i_name(clue['i'])} were found inside {l_name(clue['l'])}.",
        ]
        return rng.choice(templates)
    if t == "i_l_neq":
        templates = [
            f"{i_name(clue['i']).capitalize()} was definitely not in {l_name(clue['l'])}.",
            f"No sign of {i_name(clue['i'])} ever appeared inside {l_name(clue['l'])}.",
        ]
        return rng.choice(templates)
    if t == "s_in_two_l":
        return f"{s_name(clue['s'])} was seen in either {l_name(clue['l1'])} or {l_name(clue['l2'])}."
    if t == "s_in_two_i":
        return f"{s_name(clue['s'])} was carrying either {i_name(clue['i1'])} or {i_name(clue['i2'])}."
    if t == "either_si_or_il":
        return (
            f"Either {s_name(clue['s'])} held {i_name(clue['i'])}, "
            f"or {i_name(clue['i2'])} was inside {l_name(clue['l'])} — but not both."
        )
    if t == "same_not_s":
        return (
            f"The person with {i_name(clue['i'])} was in {l_name(clue['l'])}, "
            f"and witnesses are certain it was not {s_name(clue['s'])}."
        )
    raise ValueError(t)


def verify_cluegrid_unique(n: int, clues: List[Dict[str, Any]]) -> List[Tuple[Tuple[int, ...], Tuple[int, ...]]]:
    states = _all_cluegrid_states(n)
    return [st for st in states if all(_eval_clue(c, st) for c in clues)]


def generate_cluegrid_puzzle(case_num: int, difficulty: str = "detective", seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate a ClueGrid deduction puzzle with exhaustively verified unique solution.
    difficulty: 'novice' (3x3), 'detective' (4x4), 'mastermind' (4x4 fewer direct clues)
    """
    rng = random.Random(seed if seed is not None else 10000 + case_num * 7919)
    n = 3 if difficulty == "novice" else 4
    theme = THEMES[(case_num - 1) % len(THEMES)]

    suspects = rng.sample(theme["suspects"], n)
    items = rng.sample(theme["items"], n)
    locations = rng.sample(theme["locations"], n)

    ip_true = list(range(n))
    lp_true = list(range(n))
    rng.shuffle(ip_true)
    rng.shuffle(lp_true)
    truth = (tuple(ip_true), tuple(lp_true))

    # Build candidate pool of true clues
    candidates: List[Tuple[int, Dict[str, Any]]] = []  # (weight, clue)
    for s in range(n):
        for i in range(n):
            if ip_true[s] == i:
                w = 4 if difficulty == "novice" else (2 if difficulty == "detective" else 1)
                candidates.append((w, {"type": "s_i_eq", "s": s, "i": i}))
            else:
                candidates.append((5, {"type": "s_i_neq", "s": s, "i": i}))
        for l in range(n):
            if lp_true[s] == l:
                w = 4 if difficulty == "novice" else (2 if difficulty == "detective" else 1)
                candidates.append((w, {"type": "s_l_eq", "s": s, "l": l}))
            else:
                candidates.append((5, {"type": "s_l_neq", "s": s, "l": l}))

    for i in range(n):
        holder = ip_true.index(i)
        true_l = lp_true[holder]
        for l in range(n):
            if l == true_l:
                candidates.append((6, {"type": "i_l_eq", "i": i, "l": l}))
                # same_not_s
                for other_s in range(n):
                    if other_s != holder:
                        candidates.append((6 if difficulty != "novice" else 3, {"type": "same_not_s", "i": i, "l": l, "s": other_s}))
            else:
                candidates.append((5, {"type": "i_l_neq", "i": i, "l": l}))

    for s in range(n):
        true_l = lp_true[s]
        other_ls = [l for l in range(n) if l != true_l]
        for ol in other_ls:
            pair = [true_l, ol]
            rng.shuffle(pair)
            candidates.append((4 if difficulty != "novice" else 2, {"type": "s_in_two_l", "s": s, "l1": pair[0], "l2": pair[1]}))
        true_i = ip_true[s]
        other_is = [i for i in range(n) if i != true_i]
        for oi in other_is:
            pair = [true_i, oi]
            rng.shuffle(pair)
            candidates.append((4 if difficulty != "novice" else 2, {"type": "s_in_two_i", "s": s, "i1": pair[0], "i2": pair[1]}))

    if difficulty == "mastermind":
        # Add XOR clues that hold for truth
        for s in range(n):
            for i in range(n):
                c1 = ip_true[s] == i
                for i2 in range(n):
                    for l in range(n):
                        c2 = lp_true[ip_true.index(i2)] == l
                        if c1 != c2 and i != i2:
                            candidates.append((4, {"type": "either_si_or_il", "s": s, "i": i, "i2": i2, "l": l}))

    # Filter out any clue that doesn't hold (sanity)
    candidates = [(w, c) for w, c in candidates if _eval_clue(c, truth)]

    # Greedy selection toward unique solution with weighted randomness
    remaining = _all_cluegrid_states(n)
    selected: List[Dict[str, Any]] = []
    used_sigs = set()

    while len(remaining) > 1:
        scored = []
        for w, c in candidates:
            sig = json.dumps(c, sort_keys=True)
            if sig in used_sigs:
                continue
            nxt = [st for st in remaining if _eval_clue(c, st)]
            eliminated = len(remaining) - len(nxt)
            if eliminated <= 0:
                continue
            # Prefer informative clues that don't give away everything immediately on mastermind
            if difficulty == "mastermind" and c["type"] in ("s_i_eq", "s_l_eq") and len(selected) < 2:
                continue
            score = eliminated * w * (0.7 + rng.random() * 0.6)
            scored.append((score, c, nxt, sig))
        if not scored:
            # fallback allow any remaining candidate
            for w, c in candidates:
                sig = json.dumps(c, sort_keys=True)
                if sig in used_sigs:
                    continue
                nxt = [st for st in remaining if _eval_clue(c, st)]
                if len(nxt) < len(remaining):
                    scored.append((len(remaining) - len(nxt), c, nxt, sig))
        scored.sort(key=lambda x: x[0], reverse=True)
        top_k = scored[: max(1, min(5, len(scored)))]
        _, chosen, nxt_remaining, sig = rng.choice(top_k)
        selected.append(chosen)
        used_sigs.add(sig)
        remaining = nxt_remaining

    # Minimize: remove any redundant clues so every clue genuinely matters
    minimized = list(selected)
    idx = 0
    while idx < len(minimized):
        trial = minimized[:idx] + minimized[idx + 1 :]
        if len(verify_cluegrid_unique(n, trial)) == 1:
            minimized = trial
        else:
            idx += 1

    # Final strict verification
    sols = verify_cluegrid_unique(n, minimized)
    assert len(sols) == 1 and sols[0] == truth, f"ClueGrid #{case_num} failed unique check: {len(sols)}"

    rng.shuffle(minimized)
    clue_texts = [_format_clue_text(c, suspects, items, locations, rng) for c in minimized]

    # Pick culprit & crime scene
    culprit_idx = rng.randrange(n)
    culprit_item = ip_true[culprit_idx]
    culprit_loc = lp_true[culprit_idx]
    crime_clue = f"Final Evidence: The incident occurred inside the {locations[culprit_loc][0]}."

    title = CLUEGRID_CASE_TITLES[(case_num - 1) % len(CLUEGRID_CASE_TITLES)]
    slug = f"case-{case_num:02d}-" + "".join(ch if ch.isalnum() else "-" for ch in title.lower()).strip("-")
    while "--" in slug:
        slug = slug.replace("--", "-")

    return {
        "id": f"clue-{case_num:03d}",
        "caseNumber": case_num,
        "slug": slug,
        "title": title,
        "difficulty": difficulty,
        "size": n,
        "setting": theme["setting"],
        "genre": theme["genre"],
        "hook": theme["hook"],
        "suspects": [{"name": s[0], "emoji": s[1], "bio": s[2]} for s in suspects],
        "items": [{"name": it[0], "emoji": it[1]} for it in items],
        "locations": [{"name": loc[0], "emoji": loc[1]} for loc in locations],
        "clues": clue_texts,
        "crimeClue": crime_clue,
        "solution": {
            "suspectToItem": list(ip_true),
            "suspectToLoc": list(lp_true),
            "culprit": culprit_idx,
            "weapon": culprit_item,
            "location": culprit_loc,
        },
        "verifiedUnique": True,
    }


# ============================================================================
# 2. CROWNGRID — Queens / Star Battle Region Logic Generator & Exact Solver
# ============================================================================

def _solve_crowngrid_count(regions: List[List[int]], limit: int = 2) -> List[List[int]]:
    """Exact solver for CrownGrid (1 crown per row, col, region; no 8-neighbor adjacency)."""
    n = len(regions)
    # Precompute cells per region
    reg_cells: List[List[Tuple[int, int]]] = [[] for _ in range(n)]
    for r in range(n):
        for c in range(n):
            reg_cells[regions[r][c]].append((r, c))

    used_row = [False] * n
    used_col = [False] * n
    used_reg = [False] * n
    placed: List[Tuple[int, int]] = []
    solutions: List[List[int]] = []

    def conflicts(r: int, c: int) -> bool:
        for pr, pc in placed:
            if abs(pr - r) <= 1 and abs(pc - c) <= 1:
                return True
        return False

    def backtrack(depth: int) -> None:
        if len(solutions) >= limit:
            return
        if depth == n:
            sol = [-1] * n
            for r, c in placed:
                sol[r] = c
            solutions.append(sol)
            return

        # MRV: pick unused region with fewest valid cells
        best_reg = -1
        best_opts: Optional[List[Tuple[int, int]]] = None
        for reg in range(n):
            if used_reg[reg]:
                continue
            opts = [
                (r, c)
                for (r, c) in reg_cells[reg]
                if not used_row[r] and not used_col[c] and not conflicts(r, c)
            ]
            if not opts:
                return
            if best_opts is None or len(opts) < len(best_opts):
                best_opts = opts
                best_reg = reg
                if len(best_opts) == 1:
                    break

        assert best_opts is not None
        used_reg[best_reg] = True
        for r, c in best_opts:
            used_row[r] = True
            used_col[c] = True
            placed.append((r, c))
            backtrack(depth + 1)
            placed.pop()
            used_row[r] = False
            used_col[c] = False
            if len(solutions) >= limit:
                break
        used_reg[best_reg] = False

    backtrack(0)
    return solutions


def _random_non_touching_queens(n: int, rng: random.Random) -> List[int]:
    cols = list(range(n))
    for _ in range(2000):
        rng.shuffle(cols)
        if all(abs(cols[r] - cols[r + 1]) > 1 for r in range(n - 1)):
            return cols
    raise RuntimeError(f"Could not find valid crown placement for n={n}")


def _is_region_connected(regions: List[List[int]], reg_id: int) -> bool:
    n = len(regions)
    cells = [(r, c) for r in range(n) for c in range(n) if regions[r][c] == reg_id]
    if not cells:
        return False
    seen = {cells[0]}
    stack = [cells[0]]
    while stack:
        r, c = stack.pop()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and regions[nr][nc] == reg_id and (nr, nc) not in seen:
                seen.add((nr, nc))
                stack.append((nr, nc))
    return len(seen) == len(cells)


def generate_crowngrid_puzzle(puzzle_num: int, size: int = 7, seed: Optional[int] = None) -> Dict[str, Any]:
    """Generate a contiguous color-region CrownGrid puzzle with strictly unique solution."""
    rng = random.Random(seed if seed is not None else 50000 + puzzle_num * 4099 + size * 131)
    diff_map = {6: "easy", 7: "medium", 8: "hard", 9: "master"}
    difficulty = diff_map.get(size, "medium")

    for attempt in range(400):
        sol = _random_non_touching_queens(size, rng)
        sol_set = {(r, sol[r]) for r in range(size)}
        regions = [[-1] * size for _ in range(size)]
        frontiers: List[List[Tuple[int, int]]] = [[] for _ in range(size)]
        counts = [1] * size

        for r, c in enumerate(sol):
            regions[r][c] = r
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size:
                    frontiers[r].append((nr, nc))

        unassigned = size * size - size
        weights = [rng.uniform(0.25, 2.2) for _ in range(size)]
        while unassigned > 0:
            avail_regs = []
            for reg in range(size):
                frontiers[reg] = [(r, c) for (r, c) in frontiers[reg] if regions[r][c] == -1]
                if frontiers[reg]:
                    avail_regs.append(reg)
            if not avail_regs:
                break
            reg = rng.choices(avail_regs, weights=[weights[r] / (counts[r] ** 0.35) for r in avail_regs], k=1)[0]
            r, c = frontiers[reg].pop(rng.randrange(len(frontiers[reg])))
            if regions[r][c] != -1:
                continue
            regions[r][c] = reg
            counts[reg] += 1
            unassigned -= 1
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size and regions[nr][nc] == -1:
                    frontiers[reg].append((nr, nc))

        if unassigned != 0:
            continue

        # Conflict-guided carving: eliminate alternate solutions while keeping regions connected
        for _ in range(40):
            sols = _solve_crowngrid_count(regions, limit=2)
            if len(sols) == 1:
                break
            if len(sols) == 0:
                break
            alt = sols[1] if sols[0] == sol else sols[0]
            # Find alt-only cells that can be reassigned to an adjacent region (different from its current)
            alt_only = [(r, alt[r]) for r in range(size) if (r, alt[r]) not in sol_set]
            rng.shuffle(alt_only)
            mutated = False
            for r, c in alt_only:
                old_reg = regions[r][c]
                if counts[old_reg] <= 2:
                    continue
                nbr_regs = list({
                    regions[r + dr][c + dc]
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= r + dr < size and 0 <= c + dc < size and regions[r + dr][c + dc] != old_reg
                })
                rng.shuffle(nbr_regs)
                for nreg in nbr_regs:
                    regions[r][c] = nreg
                    if _is_region_connected(regions, old_reg):
                        counts[old_reg] -= 1
                        counts[nreg] += 1
                        mutated = True
                        break
                    regions[r][c] = old_reg
                if mutated:
                    break
            if not mutated:
                # Try any boundary cell not in sol_set to break symmetry
                boundary = [
                    (r, c)
                    for r in range(size)
                    for c in range(size)
                    if (r, c) not in sol_set and counts[regions[r][c]] > 2
                ]
                rng.shuffle(boundary)
                for r, c in boundary[:20]:
                    old_reg = regions[r][c]
                    nbr_regs = [
                        regions[r + dr][c + dc]
                        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= r + dr < size and 0 <= c + dc < size and regions[r + dr][c + dc] != old_reg
                    ]
                    if not nbr_regs:
                        continue
                    nreg = rng.choice(nbr_regs)
                    regions[r][c] = nreg
                    if _is_region_connected(regions, old_reg):
                        counts[old_reg] -= 1
                        counts[nreg] += 1
                        mutated = True
                        break
                    regions[r][c] = old_reg
                if not mutated:
                    break

        singletons = sum(1 for cnt in counts if cnt == 1)
        if singletons > (1 if size <= 6 else 0):
            continue

        sols = _solve_crowngrid_count(regions, limit=2)
        if len(sols) == 1:
            assert sols[0] == sol
            # Relabel region IDs in canonical reading order for cleaner visuals
            remap: Dict[int, int] = {}
            next_id = 0
            clean_regions = [[0] * size for _ in range(size)]
            for r in range(size):
                for c in range(size):
                    old = regions[r][c]
                    if old not in remap:
                        remap[old] = next_id
                        next_id += 1
                    clean_regions[r][c] = remap[old]
            return {
                "id": f"crown-{puzzle_num:03d}",
                "puzzleNumber": puzzle_num,
                "slug": f"crowngrid-{puzzle_num:02d}-{size}x{size}-{difficulty}",
                "title": f"CrownGrid #{puzzle_num} ({size}×{size} {difficulty.title()})",
                "size": size,
                "difficulty": difficulty,
                "regions": clean_regions,
                "solution": sol,
                "verifiedUnique": True,
            }

    raise RuntimeError(f"Failed to generate unique CrownGrid #{puzzle_num} of size {size}")


# ============================================================================
# 3. PICGRID — Cozy Pixel-Art Nonograms with Unique-Solution Verification
# ============================================================================

RAW_NONOGRAMS: List[Tuple[str, str, str, List[str]]] = [
    ("Cozy Teacup", "Cozy Café", "#d97757", [
        "...#..#...",
        "..#..#....",
        "..........",
        ".#######..",
        ".#######.#",
        ".#######.#",
        ".#######..",
        "..#####...",
        ".#######..",
        "..........",
    ]),
    ("Sleepy Cat", "Cozy Pets", "#e09f3e", [
        ".#......#.",
        ".##....##.",
        ".########.",
        ".##.##.##.",
        ".########.",
        "..##..##..",
        "..######..",
        ".########.",
        ".########.",
        "..##..##..",
    ]),
    ("Potted Bonsai", "Botanical", "#4d9078", [
        "....###...",
        "..#######.",
        ".#########",
        "..###.###.",
        "....###...",
        ".....##...",
        "....##....",
        "..#######.",
        "...#####..",
        "...#####..",
    ]),
    ("Crescent Moon", "Night Sky", "#6366f1", [
        "....####..",
        "..#####...",
        ".#####....",
        ".####...#.",
        "####...###",
        "####....#.",
        ".####.....",
        ".#####....",
        "..#####...",
        "....####..",
    ]),
    ("Steaming Ramen", "Comfort Food", "#c8553d", [
        "..#.#.#...",
        ".#.#.#....",
        "..........",
        "##########",
        "##########",
        ".########.",
        "..######..",
        "...####...",
        "..######..",
        "..........",
    ]),
    ("Coastal Lighthouse", "Seaside", "#3a86ff", [
        "....##....",
        "...####...",
        "..#.##.#..",
        "...####...",
        "...####...",
        "..######..",
        "..##..##..",
        "..######..",
        ".########.",
        "##########",
    ]),
    ("Forest Mushroom", "Woodland", "#c1121f", [
        "...####...",
        ".########.",
        "##.##.####",
        "####.##.##",
        "##########",
        "...####...",
        "...####...",
        "...####...",
        "..######..",
        "..........",
    ]),
    ("Rainy Umbrella", "Rainy Day", "#457b9d", [
        "....##....",
        "..######..",
        ".########.",
        "##########",
        "....##....",
        "....##....",
        "....##....",
        "..#.##....",
        "..####....",
        "...##.....",
    ]),
    ("Vintage Book", "Reading Nook", "#8d5524", [
        ".########.",
        "##......##",
        "##.####.##",
        "##......##",
        "##.####.##",
        "##......##",
        "##.####.##",
        "##......##",
        ".########.",
        "..#######.",
    ]),
    ("Evening Campfire", "Outdoors", "#e76f51", [
        "....#.....",
        "...###....",
        "..#####...",
        ".###.###..",
        ".##...##..",
        "..#####...",
        ".##...##..",
        "####.####.",
        ".##...##..",
        "..........",
    ]),
    ("Little Ghost", "Whimsical", "#6d597a", [
        "...####...",
        "..######..",
        ".########.",
        ".##.##.##.",
        ".########.",
        ".########.",
        ".########.",
        ".########.",
        ".##.##.##.",
        ".#..##..#.",
    ]),
    ("Sailboat", "Seaside", "#2a9d8f", [
        "....#.....",
        "....##....",
        "...###....",
        "..####....",
        ".#####....",
        "....#.....",
        "##########",
        ".########.",
        "..######..",
        "..........",
    ]),
    ("Desk Cactus", "Botanical", "#52796f", [
        "....##....",
        ".#..##..#.",
        ".#..##..#.",
        ".####...#.",
        "....#####.",
        "....##....",
        "..######..",
        "..######..",
        "...####...",
        "...####...",
    ]),
    ("Warm Croissant", "Cozy Café", "#d4a373", [
        "..........",
        "...####...",
        ".########.",
        "###.##.###",
        "##..##..##",
        "##..##..##",
        "###....###",
        ".##....##.",
        "..........",
        "..........",
    ]),
    ("Pocket Watch", "Vintage", "#b08968", [
        "...####...",
        "....##....",
        "..######..",
        ".##.##.##.",
        "##..##..##",
        "##..###.##",
        "##......##",
        ".##....##.",
        "..######..",
        "..........",
    ]),
    ("Origami Heart", "Paper Craft", "#e63946", [
        "..........",
        ".###..###.",
        "##########",
        "##########",
        "##########",
        ".########.",
        "..######..",
        "...####...",
        "....##....",
        "..........",
    ]),
    ("Vinyl Record", "Lo-Fi Music", "#3d405b", [
        "..######..",
        ".########.",
        "###....###",
        "##..##..##",
        "##.#..#.##",
        "##.#..#.##",
        "##..##..##",
        "###....###",
        ".########.",
        "..######..",
    ]),
    ("Paper Lantern", "Night Market", "#e9c46a", [
        "....##....",
        "..######..",
        ".########.",
        "##.####.##",
        "##.####.##",
        "##.####.##",
        ".########.",
        "..######..",
        "....##....",
        "...#..#...",
    ]),
    ("Snowy Pine", "Winter", "#264653", [
        "....##....",
        "...####...",
        "..######..",
        "...####...",
        "..######..",
        ".########.",
        "##########",
        "....##....",
        "....##....",
        "..######..",
    ]),
    ("Cottage Home", "Cozy Village", "#bc6c25", [
        "....##....",
        "...####...",
        "..######..",
        ".########.",
        "##########",
        ".########.",
        ".##.##.##.",
        ".##.##.##.",
        ".########.",
        ".########.",
    ]),
    ("Butterfly", "Garden", "#9b5de5", [
        ".##....##.",
        "####..####",
        "####..####",
        ".########.",
        "..######..",
        ".########.",
        "####..####",
        ".###..###.",
        "..#....#..",
        "..........",
    ]),
    ("Hourglass", "Time Craft", "#b5838d", [
        ".########.",
        "..######..",
        "...####...",
        "....##....",
        "....##....",
        "...####...",
        "..##..##..",
        ".########.",
        ".########.",
        "..........",
    ]),
    ("Mountain Peak", "Outdoors", "#4a4e69", [
        "........#.",
        ".......###",
        "...#..####",
        "..###.####",
        ".#########",
        "##########",
        "##########",
        "##########",
        "##########",
        "..........",
    ]),
    ("Coffee Kettle", "Cozy Café", "#6c584c", [
        "...####...",
        "....##....",
        "..######..",
        ".########.",
        "##########",
        "#.######.#",
        "#.######.#",
        "..######..",
        ".########.",
        "..........",
    ]),
    ("Shooting Star", "Night Sky", "#f4a261", [
        "......##..",
        ".....####.",
        "....######",
        "...#######",
        "..#####...",
        ".####.#...",
        "###.......",
        "##........",
        "#.........",
        "..........",
    ]),
    ("Tulip Bloom", "Botanical", "#e07a5f", [
        ".#..##..#.",
        ".########.",
        ".########.",
        "..######..",
        "...####...",
        "....##....",
        "..#.###...",
        "...###....",
        "....##....",
        "...####...",
    ]),
    ("Key to the Study", "Vintage", "#bc6c25", [
        "..####....",
        ".##..##...",
        ".##..##...",
        "..####....",
        "....##....",
        "....##....",
        "....####..",
        "....##....",
        "....#####.",
        "..........",
    ]),
    ("Candle Flame", "Evening", "#e9c46a", [
        "....##....",
        "...####...",
        "...####...",
        "....##....",
        "...####...",
        "...####...",
        "...####...",
        "...####...",
        "..######..",
        ".########.",
    ]),
    ("Crown Jewel", "Royal", "#f59e0b", [
        "..........",
        "#...##...#",
        "##..##..##",
        "###.##.###",
        "##########",
        "##########",
        ".########.",
        ".########.",
        "..######..",
        "..........",
    ]),
    ("Friendly Owl", "Woodland", "#7f5539", [
        ".##....##.",
        ".########.",
        "##.####.##",
        "##.#..#.##",
        "##########",
        ".########.",
        ".##.##.##.",
        ".########.",
        "..######..",
        "..##..##..",
    ]),
    ("Fountain Pen", "Stationery", "#334155", [
        ".......##.",
        "......###.",
        ".....####.",
        "....####..",
        "...####...",
        "..####....",
        ".####.....",
        ".###......",
        ".##.......",
        "#.........",
    ]),
    ("Koi Pond Fish", "Zen Garden", "#ef4444", [
        "....####..",
        "..#######.",
        ".###.#####",
        "##########",
        ".########.",
        "..######..",
        "....####..",
        "...##..##.",
        "..##....##",
        "..........",
    ]),
    ("Tea Pot", "Cozy Café", "#457b9d", [
        "....##....",
        "..######..",
        ".########.",
        "##########",
        "#.######.#",
        "#.######.#",
        "..######..",
        "...####...",
        "..######..",
        "..........",
    ]),
    ("Polaroid Camera", "Hobby", "#475569", [
        "..###.....",
        ".########.",
        "##########",
        "###.##.###",
        "##.#..#.##",
        "##.#..#.##",
        "###.##.###",
        "##########",
        ".########.",
        "..........",
    ]),
    ("Acorn", "Autumn", "#9c6644", [
        "....##....",
        "..######..",
        ".########.",
        "##########",
        "##########",
        ".########.",
        ".########.",
        "..######..",
        "...####...",
        "....##....",
    ]),
    ("Compass Rose", "Explorer", "#0284c7", [
        "....##....",
        "....##....",
        "...####...",
        "..######..",
        "##########",
        "##########",
        "..######..",
        "...####...",
        "....##....",
        "....##....",
    ]),
    ("Origami Crane", "Paper Craft", "#0ea5e9", [
        "......##..",
        ".....###..",
        "....####..",
        ".#..#####.",
        "########..",
        ".#######..",
        "..######..",
        "...####...",
        "..##..##..",
        ".#......#.",
    ]),
    ("Slice of Cake", "Cozy Café", "#f43f5e", [
        "....##....",
        "...####...",
        "..######..",
        ".########.",
        "##########",
        "##..##..##",
        "##########",
        "##########",
        "##########",
        "..........",
    ]),
    ("Music Note", "Lo-Fi Music", "#8b5cf6", [
        "....######",
        "....######",
        "....##..##",
        "....##..##",
        "....##..##",
        "..####..##",
        ".#####.###",
        ".####.####",
        "..##...##.",
        "..........",
    ]),
    ("Telescope", "Night Sky", "#1e3a8a", [
        ".......###",
        ".....#####",
        "...######.",
        ".#######..",
        "######....",
        "....##....",
        "...####...",
        "..##..##..",
        ".##....##.",
        "##......##",
    ]),
    ("Bonsai Torii", "Zen Garden", "#dc2626", [
        "##########",
        ".########.",
        "..##..##..",
        ".########.",
        "..##..##..",
        "..##..##..",
        "..##..##..",
        "..##..##..",
        ".###..###.",
        "..........",
    ]),
    ("Little Fox", "Woodland", "#ea580c", [
        "#........#",
        "##......##",
        "###....###",
        "##########",
        "##.####.##",
        ".########.",
        "..######..",
        "...####...",
        "....##....",
        "..........",
    ]),
    ("Hot Air Balloon", "Adventure", "#e11d48", [
        "...####...",
        ".########.",
        "##########",
        "##########",
        ".########.",
        "..######..",
        "...####...",
        "...#..#...",
        "...####...",
        "...####...",
    ]),
    ("Envelope Letter", "Stationery", "#0f766e", [
        "..........",
        "##########",
        "##......##",
        "###....###",
        "####..####",
        "##.####.##",
        "##..##..##",
        "##......##",
        "##########",
        "..........",
    ]),
    ("Cozy Mug", "Cozy Café", "#b45309", [
        "..#...#...",
        ".#...#....",
        "..........",
        ".######...",
        ".########.",
        ".######.#.",
        ".######.#.",
        ".########.",
        ".######...",
        "..........",
    ]),
    ("Anchor", "Seaside", "#1d4ed8", [
        "....##....",
        "...#..#...",
        "....##....",
        "..######..",
        "....##....",
        "....##....",
        "#...##...#",
        "##..##..##",
        ".########.",
        "...####...",
    ]),
    ("Chess Knight", "Board Games", "#334155", [
        "...####...",
        "..######..",
        ".###.####.",
        "#########.",
        "####.####.",
        "....#####.",
        "...######.",
        "..#######.",
        ".########.",
        "##########",
    ]),
    ("Sunburst", "Morning", "#f59e0b", [
        "....##....",
        ".#..##..#.",
        "..######..",
        "..######..",
        "##########",
        "##########",
        "..######..",
        "..######..",
        ".#..##..#.",
        "....##....",
    ]),
    ("Snowman", "Winter", "#0284c7", [
        "...####...",
        "...####...",
        "..######..",
        "..##..##..",
        "...####...",
        "..######..",
        ".########.",
        ".########.",
        "..######..",
        "..........",
    ]),
    ("Golden Bell", "Vintage", "#ca8a04", [
        "....##....",
        "...####...",
        "..######..",
        "..######..",
        ".########.",
        ".########.",
        "##########",
        "##########",
        "....##....",
        "....##....",
    ]),
]


def _line_clues(line: List[int]) -> List[int]:
    clues = []
    run = 0
    for v in line:
        if v == 1:
            run += 1
        elif run > 0:
            clues.append(run)
            run = 0
    if run > 0:
        clues.append(run)
    return clues if clues else [0]


def _gen_valid_lines(length: int, clues: List[int]) -> List[Tuple[int, ...]]:
    if clues == [0]:
        return [tuple([0] * length)]
    res: List[Tuple[int, ...]] = []

    def rec(idx: int, pos: int, current: List[int]) -> None:
        if idx == len(clues):
            res.append(tuple(current + [0] * (length - len(current))))
            return
        block = clues[idx]
        rem_blocks = clues[idx + 1 :]
        min_rem = sum(rem_blocks) + len(rem_blocks)
        max_start = length - block - min_rem
        for start in range(pos, max_start + 1):
            nxt = current + [0] * (start - len(current)) + [1] * block
            if idx < len(clues) - 1:
                nxt.append(0)
                rec(idx + 1, start + block + 1, nxt)
            else:
                rec(idx + 1, start + block, nxt)

    rec(0, 0, [])
    return res


def solve_nonogram_count(row_clues: List[List[int]], col_clues: List[List[int]], limit: int = 2) -> int:
    """Fast line-propagation + backtracking Nonogram solver counting solutions up to `limit`."""
    h = len(row_clues)
    w = len(col_clues)
    row_cands = [_gen_valid_lines(w, rc) for rc in row_clues]
    col_cands = [_gen_valid_lines(h, cc) for cc in col_clues]

    # grid: -1 unknown, 0 empty, 1 filled
    def propagate(grid: List[List[int]], rcands: List[List[Tuple[int, ...]]], ccands: List[List[Tuple[int, ...]]]):
        changed = True
        while changed:
            changed = False
            for r in range(h):
                filtered = [
                    line for line in rcands[r]
                    if all(grid[r][c] == -1 or grid[r][c] == line[c] for c in range(w))
                ]
                if not filtered:
                    return None
                rcands[r] = filtered
                for c in range(w):
                    if grid[r][c] == -1:
                        v0 = filtered[0][c]
                        if all(line[c] == v0 for line in filtered):
                            grid[r][c] = v0
                            changed = True
            for c in range(w):
                filtered = [
                    line for line in ccands[c]
                    if all(grid[r][c] == -1 or grid[r][c] == line[r] for r in range(h))
                ]
                if not filtered:
                    return None
                ccands[c] = filtered
                for r in range(h):
                    if grid[r][c] == -1:
                        v0 = filtered[0][r]
                        if all(line[r] == v0 for line in filtered):
                            grid[r][c] = v0
                            changed = True
        return grid, rcands, ccands

    count = 0

    def search(grid: List[List[int]], rcands: List[List[Tuple[int, ...]]], ccands: List[List[Tuple[int, ...]]]) -> None:
        nonlocal count
        if count >= limit:
            return
        prop = propagate(grid, rcands, ccands)
        if prop is None:
            return
        grid, rcands, ccands = prop
        # Find row with >1 candidates and minimal branching
        best_r = -1
        best_len = 10**9
        for r in range(h):
            if len(rcands[r]) > 1 and len(rcands[r]) < best_len:
                best_len = len(rcands[r])
                best_r = r
        if best_r == -1:
            count += 1
            return
        for line in rcands[best_r]:
            ng = [row[:] for row in grid]
            ng[best_r] = list(line)
            search(ng, [list(x) for x in rcands], [list(x) for x in ccands])
            if count >= limit:
                return

    init_grid = [[-1] * w for _ in range(h)]
    search(init_grid, row_cands, col_cands)
    return count


def _make_unique_nonogram_grid(rows_str: List[str]) -> List[List[int]]:
    grid = [[1 if ch == "#" else 0 for ch in row] for row in rows_str]
    h, w = len(grid), len(grid[0])

    def check(g: List[List[int]]) -> int:
        rc = [_line_clues(row) for row in g]
        cc = [_line_clues([g[r][c] for r in range(h)]) for c in range(w)]
        return solve_nonogram_count(rc, cc, limit=2)

    if check(grid) == 1:
        return grid

    # Minimal 1-pixel or 2-pixel deterministic tie-breaker preserving silhouette
    for r in range(h):
        for c in range(w):
            grid[r][c] ^= 1
            if check(grid) == 1:
                return grid
            grid[r][c] ^= 1

    # 2-pixel repair near borders/interior
    for r1 in range(h):
        for c1 in range(w):
            grid[r1][c1] ^= 1
            for r2 in range(r1, h):
                for c2 in range(w):
                    if (r1, c1) == (r2, c2):
                        continue
                    grid[r2][c2] ^= 1
                    if check(grid) == 1:
                        return grid
                    grid[r2][c2] ^= 1
            grid[r1][c1] ^= 1

    raise RuntimeError("Could not uniquely stabilize nonogram grid")


def build_verified_picgrids() -> List[Dict[str, Any]]:
    puzzles: List[Dict[str, Any]] = []
    for idx, (title, category, accent, raw_rows) in enumerate(RAW_NONOGRAMS, start=1):
        grid = _make_unique_nonogram_grid(raw_rows)
        h, w = len(grid), len(grid[0])
        row_clues = [_line_clues(row) for row in grid]
        col_clues = [_line_clues([grid[r][c] for r in range(h)]) for c in range(w)]
        assert solve_nonogram_count(row_clues, col_clues, limit=2) == 1
        filled = sum(sum(r) for r in grid)
        difficulty = "cozy" if filled >= 46 else ("classic" if filled >= 34 else "tricky")
        slug = f"picgrid-{idx:02d}-" + "".join(ch if ch.isalnum() else "-" for ch in title.lower()).strip("-")
        while "--" in slug:
            slug = slug.replace("--", "-")
        puzzles.append({
            "id": f"pic-{idx:03d}",
            "puzzleNumber": idx,
            "slug": slug,
            "title": title,
            "category": category,
            "accent": accent,
            "difficulty": difficulty,
            "width": w,
            "height": h,
            "rowClues": row_clues,
            "colClues": col_clues,
            "solution": grid,
            "verifiedUnique": True,
        })
    return puzzles


def generate_full_catalog() -> Dict[str, Any]:
    """Generate and mathematically verify the complete Day 1 catalog for web + printable books."""
    cluegrids = []
    # 60 distinct verified ClueGrid mysteries (12 novice 3x3, 30 detective 4x4, 18 mastermind 4x4)
    for i in range(1, 61):
        if i <= 12:
            diff = "novice"
        elif i <= 42:
            diff = "detective"
        else:
            diff = "mastermind"
        cluegrids.append(generate_cluegrid_puzzle(i, difficulty=diff))

    crowngrids = []
    # 100 distinct verified CrownGrid puzzles: 25x 6x6, 35x 7x7, 25x 8x8, 15x 9x9
    sizes = [6] * 25 + [7] * 35 + [8] * 25 + [9] * 15
    for idx, sz in enumerate(sizes, start=1):
        crowngrids.append(generate_crowngrid_puzzle(idx, size=sz))

    picgrids = build_verified_picgrids()

    return {
        "cluegrids": cluegrids,
        "crowngrids": crowngrids,
        "picgrids": picgrids,
    }


if __name__ == "__main__":
    cat = generate_full_catalog()
    print(
        json.dumps(
            {
                "ok": True,
                "cluegrids": len(cat["cluegrids"]),
                "crowngrids": len(cat["crowngrids"]),
                "picgrids": len(cat["picgrids"]),
                "allVerifiedUnique": (
                    all(p["verifiedUnique"] for p in cat["cluegrids"])
                    and all(p["verifiedUnique"] for p in cat["crowngrids"])
                    and all(p["verifiedUnique"] for p in cat["picgrids"])
                ),
            },
            indent=2,
        )
    )
