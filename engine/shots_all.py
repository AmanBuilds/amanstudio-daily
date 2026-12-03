# Egypt (ts5) + Rosetta (ts6) scenes in ONE registry (ts6 already contains copies of the Egypt scene functions).
import ts6
for _k in ("valley", "dig", "door", "stairs", "chamber", "mask", "camp", "press", "hotel", "study", "lab"):
    ts6.SHOTS[_k] = getattr(ts6, "shot_" + _k)
SHOTS = ts6.SHOTS   # same dict object -> crossfade ghosts can find every shot
