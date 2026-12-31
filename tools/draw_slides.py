#!/usr/bin/env python3
"""Draw the pictures made for the slides (anim/sl-*.svg). slide_art.py says which slide each one goes on.

    python3 tools/draw_slides.py [name …]     all of them, or only the ones named"""
import sys
from slide_kit import Pic
import slide_road
SETS = [slide_road]
try:
    import slide_car; SETS.append(slide_car)
except ModuleNotFoundError as e:
    if e.name != 'slide_car': raise
def main(names=()):
    for m in SETS:
        for fn in m.ALL:
            if names and fn.__name__ not in names: continue
            p = Pic(fn.__name__.replace('_', '-')); p.save(fn())
if __name__ == '__main__': main(sys.argv[1:])
