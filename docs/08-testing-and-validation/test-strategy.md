# Testing and Validation Strategy

## Testing pyramid

### Unit tests

- Domain rules and lifecycle transitions.
- DOI normalisation and deduplication.
- Evidence-to-claim linking.
- Budget and approval policies.
- Agent output schema validation.
- Provider adapter error mapping.

### Integration tests

- PostgreSQL repositories and migrations.
- LangGraph checkpoint persistence.
- Job queue claim/lease/retry semantics.
- Filesystem and object-store adapters.
- Connector adapters with recorded fixtures.
- Model adapters using mocks or local test servers.
- Runner dispatch using a fake runner.

### Contract tests

- API request/response schemas.
- Agent input/output schemas.
- Model-provider protocol.
- Connector protocol.
- Runner request/result protocol.
- Artifact metadata contract.

### End-to-end tests

- Create a project.
- Run literature discovery against fixture data.
- Review evidence.
- Create an experiment plan.
- Approve a safe execution.
- Run a deterministic sample workload in an isolated runner.
- Record metrics and artifacts.
- Generate a manuscript draft with resolvable references.

## Offline CI requirement

Default CI must:

- use the mock model provider;
- use fixture-based literature connectors;
- avoid paid model APIs;
- avoid uncontrolled public API dependencies;
- avoid downloading large model weights;
- use a test database service or ephemeral database.

Live connector smoke tests are optional, manually triggered, and rate limited.

## Reproducibility checks

Each experiment record should capture:

- source commit or code archive digest;
- dependency lockfile digest;
- runtime and container image digest;
- dataset identifiers and checksums;
- configuration digest;
- random seeds where meaningful;
- model/provider identity and version where available;
- command/entrypoint;
- resource policy;
- stdout/stderr artifact references;
- exit status and timestamps.

## Scientific validation checks

- Citation resolution and metadata completeness.
- Claim support coverage.
- Dataset split leakage checks where relevant.
- Baseline and ablation completeness where required.
- Metric definition and directionality.
- Statistical assumptions and uncertainty.
- Multiple-comparison or selection-bias warnings where relevant.
- Reproduction from recorded configuration.
- Explicit limitations and threats to validity.

## Release gates

A milestone cannot be marked complete until:

1. all P0 acceptance criteria pass;
2. tests run in a clean environment;
3. security-sensitive changes receive review;
4. docs and setup steps match implementation;
5. known limitations are recorded.
