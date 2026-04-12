"""
Recomputed teeter anchor frames for Nico, Noodle, and Pizza reps.
All small dogs. Frames determined by visual inspection of 240fps video.

Anchor definitions:
  f1 = Dog reached highest point on teeter, just before tilt (rough)
  f2 = Dog on horizontal teeter (rough)
  f3 = Teeter finished tilting, dog facing downwards (rough)
  f4 = LAST frame with all 4 legs on teeter
  f5 = Front paws bearing weight on ground (hind still on board)
  f6 = Hind legs leave teeter (no longer supported by board)

Note on Nico: Nico performs a trained 2-on-2-off (2o2o) contact behavior.
  - Nico_Teeter_1: No 2o2o hold observed; dog runs straight off.
  - Nico_Teeter_2,3,4: 2o2o hold present. f6 is 100-180+ frames after f5.
"""

TEETER_ANCHORS = {
    # -----------------------------------------------------------------------
    # NICO (Border Collie, 2o2o contact behavior)
    # -----------------------------------------------------------------------
    "Nico_Teeter_1": {
        # No 2o2o hold in this rep; dog runs right off.
        "f1": 770,   # Highest point on teeter, before tilt
        "f2": 810,   # Teeter approximately horizontal
        "f3": 850,   # Teeter finished tilting
        "f4": 932,   # Last frame all 4 legs on teeter
        "f5": 946,   # Front paws bearing weight on ground
        "f6": 960,   # Hind legs leave teeter
        "notes": "No 2o2o hold; dog runs off immediately.",
    },
    "Nico_Teeter_2": {
        # 2o2o hold from ~1030 to ~1130 (about 100 frames / 0.42s)
        "f1": 762,   # Near highest point on teeter
        "f2": 810,   # Teeter tilting
        "f3": 860,   # Teeter finished tilting
        "f4": 1010,  # Last frame all 4 legs on teeter
        "f5": 1025,  # Front paws bearing weight on ground
        "f6": 1155,  # Hind legs leave teeter (after 2o2o hold)
        "notes": "2o2o hold ~1030-1130. f6 is 130 frames after f5.",
    },
    "Nico_Teeter_3": {
        # 2o2o hold from ~1240 to ~1400 (about 160 frames / 0.67s)
        "f1": 950,   # Highest point on teeter
        "f2": 1010,  # Teeter tilting
        "f3": 1060,  # Teeter finished tilting
        "f4": 1210,  # Last frame all 4 legs on teeter
        "f5": 1230,  # Front paws bearing weight on ground
        "f6": 1415,  # Hind legs leave teeter (after long 2o2o hold)
        "notes": "Long 2o2o hold ~1240-1400. f6 is 185 frames after f5.",
    },
    "Nico_Teeter_4": {
        # 2o2o hold from ~1215 to ~1310 (about 95 frames / 0.40s)
        "f1": 930,   # Highest point on teeter
        "f2": 985,   # Teeter tilting
        "f3": 1040,  # Teeter finished tilting
        "f4": 1195,  # Last frame all 4 legs on teeter
        "f5": 1210,  # Front paws bearing weight on ground
        "f6": 1325,  # Hind legs leave teeter (after 2o2o hold)
        "notes": "2o2o hold ~1215-1310. f6 is 115 frames after f5.",
    },

    # -----------------------------------------------------------------------
    # NOODLE (Weimaraner, tall/leggy, slow deliberate walker)
    # -----------------------------------------------------------------------
    "Noodle_Teeter_1": {
        "f1": 1750,  # Highest point region (rough)
        "f2": 1850,  # Teeter tilting
        "f3": 1950,  # Teeter finished tilting
        "f4": 2110,  # Last frame all 4 legs on teeter
        "f5": 2135,  # Front paws bearing weight on ground
        "f6": 2158,  # Hind legs leave teeter
        "notes": "Slow walker. Long descent. f4-f6 spacing ~48 frames.",
    },
    "Noodle_Teeter_2": {
        "f1": 1450,  # Highest point region (rough)
        "f2": 1550,  # Teeter tilting
        "f3": 1650,  # Teeter finished tilting
        "f4": 1755,  # Last frame all 4 legs on teeter
        "f5": 1784,  # Front paws bearing weight on ground
        "f6": 1830,  # Hind legs leave teeter
        "notes": "Slow walker. f4-f6 spacing ~75 frames.",
    },
    "Noodle_Teeter_4": {
        "f1": 1250,  # Highest point region (rough)
        "f2": 1350,  # Teeter tilting
        "f3": 1450,  # Teeter finished tilting
        "f4": 1555,  # Last frame all 4 legs on teeter
        "f5": 1580,  # Front paws bearing weight on ground
        "f6": 1640,  # Hind legs leave teeter
        "notes": "f4-f6 spacing ~85 frames.",
    },
    "Noodle_Teeter_5": {
        "f1": 1370,  # Highest point region (rough)
        "f2": 1470,  # Teeter tilting
        "f3": 1570,  # Teeter finished tilting
        "f4": 1675,  # Last frame all 4 legs on teeter
        "f5": 1710,  # Front paws bearing weight on ground
        "f6": 1745,  # Hind legs leave teeter
        "notes": "f4-f6 spacing ~70 frames.",
    },

    # -----------------------------------------------------------------------
    # PIZZA (Weimaraner, slow/deliberate, likes to sniff at end)
    # -----------------------------------------------------------------------
    "Pizza_Teeter_1": {
        "f1": 1350,  # Highest point on teeter
        "f2": 1480,  # Teeter tilting
        "f3": 1600,  # Teeter finished tilting
        "f4": 2055,  # Last frame all 4 legs on teeter
        "f5": 2085,  # Front paws bearing weight on ground
        "f6": 2110,  # Hind legs leave teeter
        "notes": "Very slow walker. Long dwell on teeter. f3-to-f4 gap is ~455 frames.",
    },
    "Pizza_Teeter_2": {
        "f1": 1200,  # Highest point on teeter
        "f2": 1350,  # Teeter tilting
        "f3": 1500,  # Teeter finished tilting
        "f4": 1905,  # Last frame all 4 legs on teeter
        "f5": 1935,  # Front paws bearing weight on ground
        "f6": 1960,  # Hind legs leave teeter
        "notes": "Slow walker. f3-to-f4 gap is ~405 frames.",
    },
    "Pizza_Teeter_3": {
        "f1": 1600,  # Highest point on teeter
        "f2": 1750,  # Teeter tilting
        "f3": 1900,  # Teeter finished tilting
        "f4": 2305,  # Last frame all 4 legs on teeter
        "f5": 2340,  # Front paws bearing weight on ground
        "f6": 2380,  # Hind legs leave teeter
        "notes": "f3-to-f4 gap is ~405 frames.",
    },
    "Pizza_Teeter_4": {
        "f1": 1400,  # Highest point on teeter
        "f2": 1550,  # Teeter tilting
        "f3": 1700,  # Teeter finished tilting
        "f4": 2105,  # Last frame all 4 legs on teeter
        "f5": 2140,  # Front paws bearing weight on ground
        "f6": 2170,  # Hind legs leave teeter
        "notes": "f3-to-f4 gap is ~405 frames.",
    },
}


def print_summary():
    """Print a summary table of all anchor frames."""
    print(f"{'Rep':<20} {'f1':>6} {'f2':>6} {'f3':>6} {'f4':>6} {'f5':>6} {'f6':>6}  {'f5-f4':>6} {'f6-f5':>6}")
    print("-" * 90)
    for rep, data in TEETER_ANCHORS.items():
        f4, f5, f6 = data["f4"], data["f5"], data["f6"]
        f1 = data.get("f1", "")
        f2 = data.get("f2", "")
        f3 = data.get("f3", "")
        print(f"{rep:<20} {f1:>6} {f2:>6} {f3:>6} {f4:>6} {f5:>6} {f6:>6}  {f5-f4:>6} {f6-f5:>6}")


if __name__ == "__main__":
    print_summary()
