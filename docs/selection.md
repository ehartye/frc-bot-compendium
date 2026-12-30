# How season selections work

The [championship roster](../data/roster.json) retains 25 rows per ranked season. The first 20 define the primary group. A robot in positions 21–25 may also appear in the [supplement](../data/added.json). Every team and year has a single robot page.

## Two routes into the supplement

The [season calculation](../tools/roster/season.py) orders earlier events by week and event key, then plays each event’s qualifications in numeric match order. It starts each team at one third of the first week’s mean alliance score. After each qualification it distributes a fraction of the difference between the observed and predicted score across the three alliance partners. The adjustment shrinks with experience.

- **Blended** includes teams outside the championship OPR top 20 that reach the blended top 20. The model uses the earlier rating to predict division OPR. More uncertainty in observed OPR gives the prediction more weight. Each season pools all of its [divisions](../tools/roster/opr.py), including both championship sites in 2017–19.
- **Season** includes teams that reach the season top 20 without playing a championship division qualification. The season rating includes all scored qualifications through the championship and requires at least eight matches per team. A single event can suffice.

Neither ranking estimates an individual mechanism’s effectiveness. Partners, opponents, defense and schedule can change both ratings. The playoff comparison on the About page covers 2022–26 only.

## The shortened 2020 sample

The [2020 file](../data/shortened.json) records the top 20 by season rating and each team’s qualification count. The 52 events yielded 3,806 scored qualifications and 1,998 eligible teams. Teams 1690, 2910 and 1678 remain among the original eight curated examples. The remaining 17 have a separate group, with `results.shortened.rank` and `results.shortened.count` on their pages’ underlying records. There was no championship OPR or blend. The 2021 at-home examples remain curated.

## Historical inputs and reproduction

Run with Python 3.14 or newer. A fresh cache reads [The Blue Alliance event calendars](https://www.thebluealliance.com/events/2014) and individual event pages, excluding preseason and offseason events. The first run takes time because requests are spaced out. Run without `--write` to review the computed additions. Adding `--write` regenerates both selection files. It does not change robot records. Review any differences against the underlying scores and rerun the checks after updating the records.

```sh
python tools/roster/season.py local/season-cache
python tools/roster/season.py local/season-cache --write
python tools/compendium.py check
python -m unittest discover -s tools
```

The 2026-12-30 replay used [TBA’s public match archive](https://github.com/the-blue-alliance/the-blue-alliance-data/tree/5bafb8049cafae97876d595a980a2d8830f5573e/events) for 2014–19. For each official calendar entry, the source is `events/YEAR/KEY/KEY_matches.csv`. Use the event page for missing files (2019camb and 2019gafor) or events containing negative placeholders (2014waell, 2015abca, 2015incmp, 2015mifla, 2015orphi, 2015txda, 2016arlr, 2016mdbet, 2017gagai, 2019qcmo, 2019vahay). The event pages excluded 78 unscored matches. The replay also checked selected events against current pages and used event pages for all of 2020. Later score corrections may change the results of a fresh run.

| Year | Earlier events with qualifications | Championship divisions | Scored qualifications | Blended additions | Season additions |
|---|---:|---:|---:|---:|---:|
| 2014 | 98 | 4 | 9,001 | 9 | 1 |
| 2015 | 109 | 8 | 9,878 | 5 | 0 |
| 2016 | 126 | 8 | 11,063 | 6 | 0 |
| 2017 | 148 | 12 | 12,683 | 8 | 0 |
| 2018 | 162 | 12 | 14,143 | 14 | 5 |
| 2019 | 177 | 12 | 14,916 | 8 | 0 |

The replay matched all 150 stored championship entries for these six years by team, order and OPR to two decimals. Only six of the 2018 championship OPR leaders remained in the blended top 20. The five season additions that year had 9 to 24 qualification matches apiece.
