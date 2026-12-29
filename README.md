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

Python 3.14 or newer, standard library only.

## Compare mechanisms on the site

In [Find a design example](https://ehartye.github.io/frc-bot-compendium/#find), choose **acquire**, then open **Engineering filters** and select **reduce turning** and **double intake**. Under **Game piece & size**, choose **diameter** and enter 240 to 242 mm. Pin the 2022 examples from teams 67 and 1706 and select **Compare**. Only 1706 reports a pickup rotation. Expand **Check facts** to see the basis and source of a label. Unknown means there is no matching evidence in this record.

Pins stay on the page while you clear filters or switch seasons. Pin up to three mechanisms. On a narrow screen, scroll the comparison sideways. Decisions appear in search and link to the robot page.

The static site loads `data/search.json` on demand and fetches the selected seasons' public examples for comparisons. Its exact filters use the same categories and inclusive dimensions as local search. Browser keyword ranking differs from SQLite. Run `python -m unittest discover -s tools` to check the data and exports. With Node.js installed, the suite also compares browser filters with SQLite.

## Search locally by engineering problem

Use Python with SQLite FTS5 enabled. Run the first command after changing the records. It builds a fresh database in the ignored `local/` directory and replaces `local/discovery.sqlite` only after a successful build.

```sh
python tools/discovery.py build
python tools/discovery.py find --function acquire --shape sphere --text "pick up balls from floor while driving" --before 2026
python tools/discovery.py find --function acquire --problem reduce-turning --pattern double-intake --dimension diameter 240 242
python tools/discovery.py find --kind decision --text "acceleration compensation" --limit 3
python tools/discovery.py evaluate
```

The first search finds candidates for a prototype. Add `--condition driving` to require explicit evidence of collecting on the move. The second search includes teams 67 and 1706 from 2022. Adding `--metric pickup-rotation` finds team 1706's description of turning about 90 degrees at most. That number says nothing about pickup speed.

- Combine exact filters with `--text` or omit the words to browse by ID. FTS5 ranks matches to any stemmed search term using BM25, weighting names and problem statements most heavily. Ties use the stable example ID.
- Use `--problem`, `--condition`, `--failure`, `--pattern` and `--metric` with IDs from [the engineering vocabulary](data/engineering.json). See [the record model](docs/robot-model.md) for evidence grades. A missing tag means unknown. Decisions have no mechanism tags.
- `--piece` accepts the season's piece ID. Shape, material and inclusive dimension bounds in millimetres must match the same piece. `--before YEAR` excludes that season and later ones. Run `python tools/discovery.py find --help` for all filters.
- Each line is one JSON example, up to five by default. No output means no matches. Follow the source URLs on each claim. Engineering fact indexes count only claims with `part` equal to `fact`, starting at zero.

The evaluation command rebuilds an in-memory index for each cutoff in [the historical questions](tools/evaluation.json), excluding later records even from word statistics. It reports how many named precedents appear in the top five with and without filters. A missing expected ID, an uncited claim, a leaked season or a failed empty-result check makes the command fail. These examples test retrieval on a small set of questions. They do not measure performance on the field.

### Optional semantic search

Use Python 3.14 or newer and a running local Ollama with `nomic-embed-text:latest` already installed. The tools never pull a model. Rebuild after editing records or changing models. A failed build leaves your last index in place.

```sh
python tools/discovery.py build --semantic
python tools/discovery.py find --hybrid --function acquire --shape sphere --text "gather loose spherical game pieces off the carpet" --before 2022
python tools/compare_search.py
```

Only the query and public example names, types, piece shapes and cited claim text go to the loopback model. Vectors stay in the local database. Both rankings obey every exact filter. A semantic result can have no keyword match. Check its cited claims before relying on it. If the service or embeddings are unavailable, the search warns on stderr and returns filtered BM25 in the original order. A plain `build` removes embeddings.

To keep repeated calculations from overshadowing a short mechanism description, the embedding omits inferred numeric claims unless they are the only cited claims. Directly reported values stay in the embedding text. Keyword search and returned records retain all claims. Use the motion filters for numeric comparisons and rebuild with `build --semantic` after updating the records or embedding format.

Read `match` for the model digest, cosine similarity, keyword and semantic ranks, and evidence adjustment. Relevance is `1.2 / (2 + keyword rank) + 1 / (2 + semantic rank)`, counting from one and omitting an absent keyword term. The final score adds 6%, 4% or 2% for grades A, B or C respectively, with no boost for other examples. Robot ranking and capture availability carry no weight. If a phase 5 manifest exists, local results include matching URL or file digests for provenance. Keep those results private.

The comparison requires embeddings. It rebuilds the word index at each historical cutoff and reuses only independently embedded, fingerprint-matched examples from earlier seasons. It compares the original questions and [seven paraphrases](tools/paraphrases.json) against text alone and the same filtered BM25. It checks claim text and URLs against the records, without verifying live links or source accuracy. It fails on leakage, broken claim references, lost original targets or no improvement over both baselines on paraphrases. Ordinary `find --before` excludes future hits but uses full-index word statistics.

### Use examples during conceptual design

Agent FRC 0.198.0 adds a lookup before the student candidate review. In a trusted checkout of this repository, run `python tools/discovery.py build` with Python 3.14 or newer. For hybrid ranking use `build --semantic` instead. Set `FRC_EXAMPLE_PROVIDER` in the agent's environment to the absolute path of this checkout's `tools/discovery.py`. This setting authorizes executing the script. Keep it outside robot projects. From the plugin root, try this kickoff replay with Node 22 or newer.

```sh
node scripts/concept-examples.mjs --job acquire --task "intake loose pieces" --piece "foam ball" --shape sphere --constraint "floor pickup" --before 2026
```

The adapter invokes `find --hybrid --historical`. With `--before`, historical mode rebuilds candidates and keyword statistics in memory from earlier robot seasons and uses the local index for matching embeddings. It excludes later robots, though accounts about earlier robots can be retrospective. The job and optional shape are exact filters. Check dimensions, compliance and constraints against the returned examples. Keep query text public and generic.

Use the returned IDs, grades and claim-level source links to compare alternatives. Separate observed behavior from inference and weak leads. Check reported costs and failures, identify unknowns, propose a measured prototype test and verify current rules independently. An unavailable provider or empty result gives a visible gap. With a plain index the provider can still return keyword matches. See the [conceptual design guide](https://github.com/ehartye/agent-frc/blob/main/docs/concept-examples.md).

## From a concept to a mechanism

Start with a rough stroke and time budget, or a shot distance. Agent FRC preliminary design uses the same trusted `FRC_EXAMPLE_PROVIDER` as conceptual design. Motion search reads the public records directly, so it works without an index or embeddings. To replay a search from this checkout, run either command with Python 3.14 or newer.

```sh
python tools/discovery.py motion performance shot-rate --target 2 --margin 0.2 --piece cargo
python tools/discovery.py motion performance position-95-time --target 0.30 --margin 0.03
python tools/discovery.py motion launch --range-m 4 --range-tol-m 0.5 --shape sphere --before 2026
python tools/discovery.py motion lift --travel-m 1.05 --travel-tol-m 0.05 --time-s 0.4 --time-tol-s 0.05 --before 2026
```

The position query finds two arm responses within the requested window and a third that took 0.583 s. See [how to measure motion](docs/measurements.md) for the log replay. Browse [2017–2022](docs/classic-motion.md) and [2023–2026](docs/modern-motion.md) for more examples. Video timing uses playback seconds. Launcher simulations stay outside measured performance search.

Add `--json` for a structured report. See [preliminary design setup, trajectory constraints, lift and performance examples](docs/motion.md). The optional [private CAD and silhouette pilot](docs/similarity.md) retrieved fewer functionally relevant mechanisms than text. Treat shape matches as leads.

## Inventory private study materials

Run `python tools/artifacts.py` to build an offline inventory of every robot's citations, assets and image previews. Use `python tools/artifacts.py --find 2022-67/double-intake` to look up supporting sources by example ID. The manifest and any imported files stay under the ignored `local/phase5/library/` directory. Treat the output as private. The public build does not need this directory.

See [the private inventory guide](docs/artifacts.md) to import downloads, check file versions and record access failures.

Robots belong to the teams that built them. Pictures load from their original public hosts, with source links on each robot page. This project is independent of FIRST. To have something changed or removed, open an issue.

Fonts in `site/fonts` are Anybody, Hanken Grotesk, JetBrains Mono and Sofia Sans Extra Condensed, under the SIL Open Font License 1.1 (`site/fonts/OFL.txt`).

The code and text in this repository are under the MIT License (see `LICENSE`). It does not cover the robots, or the pictures, CAD, code and documents that teams published and this site links to.
