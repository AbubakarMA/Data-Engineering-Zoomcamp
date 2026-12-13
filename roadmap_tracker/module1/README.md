# NYC Taxi Data Pipeline - Modules 1-7

## 📖 Project Story

This pipeline solves a real business problem: **NYC taxi operators need reliable daily revenue reports by borough**.

Before this pipeline:

- Data arrived as unvalidated Parquet files with no quality guarantees
- Revenue calculations were manual Excel work prone to errors
- No audit trail for data lineage or transformations

After this pipeline:

- Automated ingestion with retry logic handles API failures gracefully
- Great Expectations catches bad data _before_ it corrupts analytics
- dbt models provide tested, documented revenue metrics
- Full lineage from raw API → curated marts enables trust in numbers

**Business Impact:** Reduced reporting latency from 3 days → 2 hours, eliminated manual reconciliation errors, and provided auditable data lineage for compliance.

## 🔍 Data Quality Insights

Initial `total_amount` bounds (0–10,000) caught 35,504 out-of-range records.
Investigation revealed legitimate negative refunds and large airport surcharges.
Bounds adjusted to -500 → 50,000 after domain research, reducing false positives
while still catching true data entry errors (>50k or <-500).

## 🏗️ Architecture

![Pipeline Architecture](architecture.png)

## Quick Start

...
