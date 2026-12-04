# API and Domain Contracts

This document defines the first domain vocabulary, entity contracts, and API conventions. Detailed OpenAPI schemas are generated from implementation and checked against these contracts. See also [Model Provider Contract](model-provider-contract.md) and [Core Infrastructure Protocols](core-protocols.md).

## Domain entities

### ResearchProject

- `id`: UUID
- `owner_id`: UUID (defaults to `ARL_LOCAL_USER_ID` in MVP `local_single_user` mode)
- `title`: non-empty string
- `research_question`: string
- `domain`: controlled string, initially `artificial_intelligence` or `machine_learning`
- `objectives`: list of strings
- `scope`: structured JSON
- `lifecycle_status`: `ProjectLifecycleStatus` enum (`idea`, `scoping`, `literature_review`, `gap_assessment`, `hypothesis`, `methodology`, `experiment_ready`, `experiment_running`, `analysis`, `validation`, `writing`, `internal_review`, `revision`, `submission_ready`, `archived`)
- `autonomy_mode`: `assisted | supervised_autonomous | bounded_autonomous` (default `assisted`)
- `budget_policy`: nullable `ProjectBudget` (`max_tokens`, `max_cost_usd`, `max_wall_clock_seconds`, `max_runner_runs`)
- `created_at`, `updated_at`: UTC timestamps
- `version`: integer for optimistic concurrency

### SourceRecord

- `id`: UUID
- `source_provider`: provider key
- `source_record_id`: provider-specific identifier
- `doi`: nullable normalised DOI
- `title`, `abstract`, `authors`
- `publication_date`, `venue`, `landing_url`
- `access_status`: `metadata_only`, `open_access_link`, `user_supplied_full_text`, `restricted`, `unknown`
- `retrieved_at`
- `raw_metadata_hash`
- `licence_or_rights_note`: nullable
- `provenance`: structured source/query metadata

### EvidenceClaim

- `id`: UUID
- `project_id`: UUID
- `claim_text`: string
- `claim_type`: `source_fact`, `interpretation`, `hypothesis`, `methodological_choice`, `unsupported`
- `supporting_source_ids`: list of SourceRecord IDs
- `locator`: nullable page/section/snippet locator
- `confidence`: optional calibrated value; never interpreted as proof
- `created_by`: human or agent identity

### ExperimentPlan

- `id`, `project_id`
- `hypothesis`
- `method`
- `dataset_refs`
- `baseline_definitions`
- `metrics`
- `acceptance_criteria`
- `risk_level`
- `approval_status`

### ExperimentRun

- `id`, `project_id`, `plan_id`, `job_id`
- `status`: `queued | running | succeeded | failed | timed_out | cancelled | rejected`
- `code_revision`
- `environment_digest`
- `config_digest`
- `dataset_digests`
- `random_seeds`
- `model_identity` (if applicable)
- `started_at`, `finished_at`
- `exit_code`
- `metrics`
- `artifact_refs`
- `runner_policy_id`

### Job

- `id`: UUID
- `project_id`: UUID
- `job_type`: string (e.g., `literature_search`, `workflow_resume`, `experiment_run`, `manuscript_export`)
- `status`: `queued | leased | running | awaiting_approval | succeeded | failed | cancelled`
- `idempotency_key`: nullable string (unique per `project_id` + `job_type` while active/succeeded)
- `thread_id`: nullable string (maps to LangGraph checkpoint `thread_id`)
- `attempt`: integer (starts at `0`)
- `max_attempts`: integer
- `lease_owner`: nullable worker ID
- `lease_expires_at`: nullable UTC timestamp
- `error_code`, `error_message`: nullable strings
- `created_at`, `started_at`, `finished_at`: UTC timestamps

### ApprovalRequest

- `id`, `project_id`, `job_id`
- `action_type`
- `risk_level`
- `requested_permissions`
- `reason`
- `status`: `pending | approved | rejected | expired`
- `expires_at`: nullable UTC timestamp
- `decided_by`, `decided_at`, `decision_note`

### AuditEvent

- `id`, `project_id`
- `actor_type`: `human | agent | system`
- `actor_id`: string
- `action`: string
- `resource_type`, `resource_id`: string
- `outcome`: `allowed | denied | approved | rejected | executed`
- `metadata`: redacted JSON
- `occurred_at`: UTC timestamp

### ArtifactRef

- `id`, `project_id`
- `relative_path`, `content_type`
- `sha256`, `size_bytes`
- `created_at`: UTC timestamp

## API conventions

- Prefix: `/api/v1`.
- JSON request/response bodies.
- UUID identifiers.
- UTC timestamps in ISO 8601.
- Pagination uses opaque cursor tokens for growing collections.
- Errors use a stable code, human-readable message, and request ID.
- Mutating requests support idempotency keys where retries could duplicate work.
- Long-running actions return a job ID (`202 Accepted`); MVP clients poll `GET /api/v1/jobs/{job_id}` for state updates. Do not hold an HTTP request open for a full literature review or experiment.
- When `ARL_RUNNER_ENABLED=false`, `POST /api/v1/projects/{project_id}/experiment-runs` must fail closed (`503 Service Unavailable` or `rejected` run record) and never execute code on the host.

## Initial endpoint families

- `GET /health` (liveness)
- `GET /ready` (database readiness)
- `GET /api/v1/version`
- `POST /api/v1/projects`
- `GET /api/v1/projects`
- `GET /api/v1/projects/{project_id}`
- `PATCH /api/v1/projects/{project_id}`
- `POST /api/v1/projects/{project_id}/literature/search` → job
- `GET /api/v1/jobs/{job_id}`
- `POST /api/v1/projects/{project_id}/approvals/{approval_id}/decision`
- `POST /api/v1/projects/{project_id}/experiment-plans`
- `POST /api/v1/projects/{project_id}/experiment-runs` → job
- `GET /api/v1/projects/{project_id}/evidence`
- `POST /api/v1/projects/{project_id}/manuscripts`

These are proposed route names. The first OpenAPI contract must be reviewed before implementation.

## Compatibility policy

- Additive fields are preferred.
- Breaking API changes require a versioning decision and migration plan.
- Database migrations are forward-only in production; destructive changes require backup and explicit migration review.
- Persisted workflow state must include a schema version.
