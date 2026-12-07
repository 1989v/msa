# ADR-0118: Bounded incremental refresh of official cafe evidence

- Status: Accepted
- Date: 2026-12-07
- Scope: ranking cafe ingestion and OCI scheduling

## Context

The manual cafe bulk endpoint replaces a brand and reconciles administrative corrections. Weekly official-site discovery can be incomplete, blocked, or unable to distinguish serving variants. Replacing a brand with such observations would remove recipes or invalidate confirmed corrections. Milk options also require evidence for an exact recipe; a brand advertising oat milk does not establish availability for each menu.

## Decision

Use a separate internal incremental refresh endpoint and the existing ranking administrative record storage. No new infrastructure or database migration is needed. Keep the manual bulk behavior unchanged.

The collector submits newly observed source facts, exact recipe milk evidence, and independent menu/milk observation statuses. The application validates the batch against raw source rows, retains missing recipes, merges only observed non-null fields, and projects effective rows using existing correction rules. A source delta affecting an administrative correction is retained for review without changing either raw or effective facts. New identity ambiguities and nutrition-undisclosed discoveries are retained for review, not automatically inserted.

A stable run ID and canonical content fingerprint make retries idempotent; a conflicting retry is rejected. Observation dates and map ordering do not make unchanged nutrition a new source revision. Keep eight histories per brand, its latest observation, and current exact milk evidence. Public reads use one compact evidence snapshot rather than scanning history. Each positive has its own 21-day freshness window; an unrelated failed collection cannot withdraw it. Explicit recipe revocation or a changed recipe without renewed evidence shadows prior evidence. Preserve previously confirmed linked alternative recipe keys through renewal and unknown transitions.

Expose a separate public collection summary at `GET /api/v1/ranking/cafe/collection`. Write a compact per-brand `CAFE_COLLECTION_VIEW` in the refresh transaction; legacy installations derive a bounded public summary once until compact records exist. Publish only recognized structured brand, store, and named-product observations with allowlisted official HTTPS sources and valid dates. Dated campaigns remain historical, store evidence remains store-specific, and named-product statements do not grant temperature/size-specific eligibility. This summary is shared by the milk filters and update sheet and never participates in recipe filtering or nutrition calculations.

Run the existing ingest image weekly on Sunday at 03:15 Asia/Seoul, with bounded host-serialized requests, independent brand workers, absolute HTTP and process deadlines, and durable fair-coverage cursors. Audit partial and failed sources separately from publication failure. All-down collection or failed audit publication exits nonzero; one blocked source with successfully stored observations does not fail an otherwise useful run.

## Consequences

Official changes do not automatically remove recipes, infer undisclosed values, or grant brand-wide milk availability. Review and failure outcomes require operational inspection. Public verified options can expire if fresh exact evidence cannot be obtained. Deploy the backend contract and rebuilt ingest image before enabling the CronJob. The existing suspended store refresh job remains unrelated.

Operational contract, limits, and rollout checks: [ranking-ingest runbook](../../ranking/ingest/README.md#official-cafe-menu-and-milk-refresh).
