# FRC bot compendium

Site: https://ehartye.github.io/frc-bot-compendium/

FRC robot design examples from 2017 through 2026. Ranked seasons include the top 20 by pooled championship division OPR. The 2020 and 2021 pages feature selected robots from played events and At Home respectively. The compendium records how each robot worked, what it cost, and where its team published CAD, pictures, binders and code.

- `data/robots/<year>/<team>.json`: one record per robot. `data/seasons/<year>.json`: the game.
- `data/roster.json`: the championship OPR ranking (`tools/roster/roster.py`). `data/added.json`: the robots it misses (`tools/roster/season.py`).
- `data/mechanism-types.json` lists design type IDs and their definitions. The site's **By design type** pages show examples across seasons and link to evidence.
- `docs/robot-model.md`: what a record holds and the evidence rules.
- `python tools/compendium.py find --function deliver --text "shoot on the move"`: search the examples (functions: drive, acquire, retain, transfer, position, deliver, endgame, sense, structure). It matches words, so use the terms teams use.
- `python tools/compendium.py types` lists design types. `python tools/compendium.py find --type guided-elevator --function position --limit 10` finds examples across seasons.
- `python tools/compendium.py check`: check every record.
- `python tools/build_site.py`: build the site into `dist/`.

Python 3.14, standard library only.

Robots belong to the teams that built them. Pictures load from their original public hosts, with source links on each robot page. This project is independent of FIRST. To have something changed or removed, open an issue.

Fonts in `site/fonts` are Anybody, Hanken Grotesk, JetBrains Mono and Sofia Sans Extra Condensed, under the SIL Open Font License 1.1 (`site/fonts/OFL.txt`).

The code and text in this repository are under the MIT License (see `LICENSE`). It does not cover the robots, or the pictures, CAD, code and documents that teams published and this site links to.
