# January Is America's Deadliest Month. It's Not Just the Flu.

**Channel:** [Body by Numbers](https://youtube.com/@BodyByNumbersLab)

The Python code and derived results behind the film.

**The question:** in a normal winter, about 100,000 more Americans die than at summer's pace. What are those extra deaths written down as?

These are counts of deaths across a whole country. They show when people die, not why, and they are not medical advice. Chest pain or pressure that lasts more than a few minutes, or goes away and comes back, is an emergency.

## Key findings

Winter is December to February. Each winter is compared, in deaths per day, with the mean of the summers (June to August) before and after it. One underlying cause per death.

| Extra deaths a winter | Five winters before COVID, 2014–15 to 2018–19 | Four winters since, 2022–23 to 2025–26 (provisional) |
|---|---|---|
| All causes | 99,660 | 104,787 |
| Heart disease | 28,396 (28.5%) | 26,662 (25.4%) |
| Flu and pneumonia | 9,946 (10.0%) | 10,519 (10.0%) |
| Chronic lung disease | 10,628 (10.7%) | 8,211 (7.8%) |

- **It varies:** from 69,027 (2015–16) to 130,802 (2017–18) before COVID.
- **January against August, 2014–2019:** 8,396 deaths a day against 7,074.
- **The worst winter for flu and pneumonia was also the worst for heart disease,** in both sets (2017–18 and 2024–25). Across the nine winters the correlation is 0.91. Nine winters can't prove anything.

## Limits

- **One cause per death.** A heart attack that followed the flu may be counted only as heart disease. These counts can't say how often that happens.
- **Timing isn't cause.** Cold, infections and holidays come together, and this data can't separate them.
- **The COVID winters (2019–20 to 2021–22) are left out** of both sets.
- **The newest counts are provisional** and may still change.
- The comparison of flu with heart disease was added after the first run, so treat it as exploratory. One later winter, 2022–23, had already appeared in our first run.

## How to reproduce

Python 3.10+, no extra packages.

```bash
python3 winter.py
python3 robustness.py
python3 wonder_fetch.py data/wonder   # asks CDC WONDER for the monthly counts; read its data-use terms first
python3 wonder_check.py
```

| File | What it gives | Output |
|---|---|---|
| `winter.py` | Winter against summer, by cause, 2014 on | `out/results.json` |
| `robustness.py` | The same with other definitions of winter | `out/robustness.json` |
| `wonder_check.py` | The winters since COVID, and a check against the first source | `out/wonder.json` |

Data: [bxq8-mugm](https://data.cdc.gov/d/bxq8-mugm), [9dzk-mvmi](https://data.cdc.gov/d/9dzk-mvmi) and [r8kw-7aab](https://data.cdc.gov/d/r8kw-7aab) from data.cdc.gov, and [CDC WONDER](https://wonder.cdc.gov/mcd-icd10-provisional.html), taken 23 December 2026.

## License and disclaimer

Code: MIT. The counts are US government public data; CDC does not endorse this project. Educational population data only, not individual medical advice.
