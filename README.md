# DE Job Radar

A data pipeline that tracks the Ukrainian data engineering job market:
which skills are in demand, salary ranges, remote share, and how they change over time.

## Status: v0 — raw data collection

Every day the collector downloads DOU.ua vacancy RSS feeds
(Data Engineer, Big Data, Data Science) and stores them unchanged:

```
data/raw/YYYY-MM-DD/<category>.xml
```

See `sample/data-engineer.xml` for an example of the input format (synthetic data).

## Roadmap

- [x] **v0** — daily raw snapshots of RSS feeds
- [ ] **v1** — parse into Postgres (Docker), clean salaries/locations, extract skills, SQL analytics
- [ ] **v2** — dbt models (staging → marts) with data tests
- [ ] **v3** — Airflow orchestration, second source (e.g. Djinni)
- [ ] **v4** — cloud warehouse + D3.js dashboard

## Run

```bash
python3 collect.py
```

No dependencies — standard library only.

## Data ethics

Uses the official public RSS feed, one request per category per day with pauses.
Only aggregated statistics are published, not vacancy texts.
