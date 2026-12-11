# GPCheck

Checks whether websites honor the Global Privacy Control (GPC) opt-out signal required by California's CCPA. It crawls sites with GPC off and on and compares trackers, tracking cookies and declared opt-out status.

## Results at a glance

From the 500-site study, crawled from California in November 2026. Full tables, confidence intervals and limitations are in [docs/RESULTS.md](docs/RESULTS.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/verdicts-dark.svg">
  <img alt="Verdicts for 500 sites: 196 honor GPC, 71 reduce tracking without declaring, 11 have no tracking, 47 declare an opt-out without reducing tracking, 39 ignore GPC, 136 inconclusive." src="docs/figures/verdicts-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/tracking-dark.svg">
  <img alt="Mean tracker domains per site fall from 84.4 to 44.0 with GPC on (48% fewer); tracking cookies fall from 176.9 to 60.3 (66% fewer)." src="docs/figures/tracking-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/policy-dark.svg">
  <img alt="Of 141 sites whose policy commits to honoring GPC, tracking dropped on 116 and did not drop on 25. Of 203 sites with no commitment, tracking dropped on 144 and did not drop on 59." src="docs/figures/policy-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/vendors-dark.svg">
  <img alt="Share of sites where a vendor still loads with GPC on: Google 95%, Amazon 74%, Adobe 73%, PubMatic 69%, Magnite 67%, The Trade Desk 66%, Index Exchange 64%, Microsoft 62%, LiveRamp 62%, Tapad 59%, Meta 29%." src="docs/figures/vendors-light.svg">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/categories-dark.svg">
  <img alt="Verdicts by site category. Lifestyle, health and news sites mostly honor GPC; retail, automotive, real estate and travel are largely inconclusive because bot protection blocked the crawler." src="docs/figures/categories-light.svg">
</picture>

The verdicts are automated and have not been checked by hand. The figures are drawn from the published numbers by `python docs/figures/make_figures.py`.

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
