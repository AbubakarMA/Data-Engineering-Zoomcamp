# Module 5: AI Agent Diagnosis Review

## Broken Asset

`dim_locations.sql` - Removed `location_id` to simulate pipeline failure.

## AI Diagnosis (GPT-OSS-20B via Groq)

- ✅ Correctly identified missing `location_id` column as root cause of Binder Errors.
- ✅ Correctly explained why not_null and unique tests failed.
- ❌ Hallucinated `{{ source('taxi_analytics', 'locations') }}` instead of `{{ ref('stg_taxi_zones') }}`.
- ❌ Used original casing `LocationID` instead of aliased lowercase `location_id`.

## Decision

✅ ACCEPTED: Core diagnosis that `location_id` must be added back to SELECT.
❌ REJECTED: Incorrect source reference; kept existing `{{ ref('stg_taxi_zones') }}`.
❌ CORRECTED: Changed `LocationID` to `location_id` to match staging model alias.

## Verification

All 5 dbt tests passed after applying the human-reviewed fix.
