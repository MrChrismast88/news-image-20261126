# The World in One Day — 26 November 2026

Entry for the make.fun competition **news-image-20261126**:
"Sum up 26 November's world news in one image" ($100, free entry).

## What it is

A 1024×1024 newspaper front page, **"THE WORLD IN ONE DAY"**, drawn entirely
in code. `main.py` is pure Python 3 standard library — no PIL, no network, no
external images. Every glyph (embedded 5×7 bitmap font) and every pictogram
(globe, factory, tanker, rocket, missile, skyline…) is drawn with code.

## Run it

```bash
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or any path you choose
```

Output: a 1024×1024 PNG, well under 1 MiB.

## The stories (all first reported on 26 November 2026)

1. **Lead — Trade:** Trump unveils proposed tariffs on 14 trading partners
   (China, EU, Japan, South Korea, Taiwan, India, Vietnam, Singapore,
   Switzerland, Indonesia, Malaysia, Cambodia, Thailand, Bangladesh) over
   subsidised factories / overcapacity.
2. **Cairo:** fuel tanker overturns and bursts into flames on the Warraq ring
   road — at least 31 killed, 21 injured.
3. **Space:** Pakistan's Zeeshan Ali becomes the first foreigner to board
   China's Tiangong space station.
4. **Asia:** Kim Jong Un calls for wider deployment of tactical nuclear
   weapons; Pyongyang expels a Swiss diplomat and orders its office closed
   within 48 hours.
5. **Space:** SpaceX wins US (FCC) approval to deploy up to 1 million
   satellites for orbital data centres (Starmind).
6. **Asia:** Hong Kong remembers the victims of the housing complex fire
   that killed 168 people.
7. **Strip:** New York postpones the 100th Macy's Thanksgiving Day Parade to
   Saturday over a major storm; Colombia forces rescue 76 hostages in a
   Cartagena supermarket siege.

## Files

- `main.py` — the whole generator (stdlib only)
- `entry.png` — the rendered front page (generated; see above)

## License

MIT — see `LICENSE`.
