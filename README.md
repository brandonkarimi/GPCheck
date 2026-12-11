# GPCheck

Checks whether websites honor the Global Privacy Control (GPC) opt-out signal required by California's CCPA. It crawls sites with GPC off and on and compares trackers, tracking cookies and declared opt-out status.

## Results dashboard

**[View the interactive results dashboard →](https://brandonkarimi.github.io/GPCheck/)**

The dashboard walks through the 500-site study in six short steps. It shows what each site did when GPC was on, how much tracking dropped, whether privacy-policy promises matched behavior, which tracking companies kept loading, whether the opt-out was passed on to trackers, and how results differ by type of site. Hover any bar for details, switch views with the toggles, and open the data table under each chart. It works in light and dark mode. The full write-up is in [docs/RESULTS.md](docs/RESULTS.md).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m playwright install chromium
```

## Usage

```bash
gpcheck check-gpc                     # confirm GPC is being sent
gpcheck selftest                      # run against local test sites
gpcheck crawl data/sites/sample.txt   # crawl (writes results/crawl.jsonl)
gpcheck analyze                       # report in results/analysis/
```

Run real crawls from a California IP address. The study sample is the 500 most popular sites from a hand-drawn list of US consumer sites, ranked by Tranco:

```bash
gpcheck sites                         # writes data/sites/study_500.txt and study_categories.csv
gpcheck crawl data/sites/study_500.txt --out results/study.jsonl
```

To compare what sites say with what they do, record each site's opt-out link and privacy policy. The next `gpcheck analyze` adds a "claims vs. measured behavior" section:

```bash
gpcheck policy data/sites/sample.txt  # writes results/policy.jsonl
```

To break verdicts down by site category, pass a `site,category` CSV:

```bash
gpcheck analyze --categories data/sites/sample_categories.csv
```

To classify trackers and cookies with the full public lists rather than the built-in seed lists, download them once; `gpcheck analyze` loads them from `data/lists/` automatically:

```bash
gpcheck lists                         # DuckDuckGo Tracker Radar, Disconnect, Open Cookie Database
```

Every command has more options (conditions, runs, workers, dwell time, screenshots); see `gpcheck <command> --help`.

## Development

```bash
make test                             # pytest
make lint                             # ruff
```

CI runs both on every push and pull request.

## Documentation

- [docs/METHODOLOGY.md](docs/METHODOLOGY.md): how it works, the experimental conditions and the verdicts
- [docs/RESULTS.md](docs/RESULTS.md): results of the 500-site study
- [docs/PILOT.md](docs/PILOT.md): pilot results on 30 sites
