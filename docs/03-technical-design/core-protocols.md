# Core Infrastructure Protocols

**Document status:** Approved baseline  
**Version:** 0.2.0  
**Last updated:** 2026-12-04

All protocols below live in `arl.domain` and are implemented by `arl.infrastructure` adapters injected at composition boundaries.

---

## 1. `JobQueue` (`ADR-0002`)

Manages durable background work in PostgreSQL without requiring Redis or Temporal in MVP.

```python
class JobQueue(Protocol):
    async def enqueue(self, command: EnqueueJob) -> Job: ...
    async def claim_next(self, worker_id: str, job_types: list[str] | None = None) -> Job | None: ...
    async def renew_lease(self, job_id: UUID, worker_id: str, lease_seconds: int) -> bool: ...
    async def complete(self, job_id: UUID, worker_id: str, result_ref: dict[str, Any] | None = None) -> None: ...
    async def fail(self, job_id: UUID, worker_id: str, error_code: str, error_message: str, retryable: bool) -> None: ...
    async def cancel(self, job_id: UUID, reason: str) -> None: ...
    async def get(self, job_id: UUID) -> Job | None: ...
```

### Responsibilities & Failure Behavior
- **Idempotency:** `enqueue` accepts an optional `idempotency_key` scoped by `(project_id, job_type)`. Duplicate active/completed keys return the existing `Job` without creating duplicate work.
- **Claiming & Leasing:** `claim_next` uses atomic row locking (`SELECT ... FOR UPDATE SKIP LOCKED`) and sets `lease_expires_at`. Expired leases become eligible for recovery by another worker.
- **Retries:** Only transient failures (`retryable=True`) are retried up to `max_attempts` with exponential backoff; policy denials and validation errors fail immediately (`retryable=False`).

---

## 2. `ExecutionRunner` (`ADR-0005`, `FR-032`–`FR-035`)

Isolates all model-generated or user-supplied research code from the API and control-plane host.

```python
class ExecutionRunner(Protocol):
    async def validate_policy(self, request: ExecutionRequest, policy: RunnerPolicy) -> PolicyCheckResult: ...
    async def execute(self, request: ExecutionRequest, policy: RunnerPolicy) -> ExecutionResult: ...
    async def cancel(self, run_id: UUID) -> None: ...
    async def health(self) -> RunnerHealth: ...
```

### Key Contracts
- **`ExecutionRequest`:** `run_id`, `project_id`, `code_artifact_refs`, `entrypoint`, `input_mounts` (declared read-only paths/artifacts), `environment_image`, `config_digest`, `random_seeds`.
- **`RunnerPolicy`:** `policy_id`, `cpu_limit`, `memory_mb`, `wall_clock_seconds`, `max_pids`, `disk_quota_mb`, `network_enabled` (default `False`), `allowed_destinations` (empty by default), `allowed_images`, `requires_approval`.
- **`ExecutionResult`:** `run_id`, `status` (`succeeded | failed | timed_out | cancelled | rejected`), `exit_code`, `stdout_artifact_ref`, `stderr_artifact_ref`, `output_artifact_refs`, `image_digest`, `started_at`, `finished_at`, `resource_usage`.

### Failure & Security Behavior
- **`NoOpRunner` (when `ARL_RUNNER_ENABLED=false`):** Must **fail closed**—`execute()` immediately returns `status="rejected"` with a clear policy reason. It must never fall back to `subprocess` or host execution.
- **Local Docker Adapter (MVP):** Invoked by `worker` behind `ExecutionRunner`. Enforces `--user` non-root, `--network=none` by default, `--cap-drop=ALL`, read-only input mounts, bounded output directory, no Docker socket mount, no provider credentials in env, and secret redaction on captured stdout/stderr.

---

## 3. `ArtifactStore`

Provides content-addressed/immutable storage for experiment outputs, logs, uploaded PDFs, and exported manuscripts.

```python
class ArtifactStore(Protocol):
    async def put_bytes(self, project_id: UUID, relative_path: str, data: bytes, content_type: str) -> ArtifactRef: ...
    async def get_bytes(self, artifact_ref: ArtifactRef) -> bytes: ...
    async def exists(self, artifact_ref: ArtifactRef) -> bool: ...
    async def delete_project_artifacts(self, project_id: UUID) -> None: ...
```

### Responsibilities & Failure Behavior
- Computes `sha256` digest and `size_bytes` on write (`ArtifactRef`).
- Rejects path-traversal attempts (`..`, absolute paths) at the protocol boundary.
- Local MVP uses `LocalFilesystemArtifactStore` under `ARL_ARTIFACT_ROOT`; later phases swap in an S3-compatible adapter.

---

## 4. `AuditLogger` (`FR-053`)

Records immutable, append-only security, approval, and autonomous-action events.

```python
class AuditLogger(Protocol):
    async def record(self, event: AuditEventCreate) -> AuditEvent: ...
    async def list_for_project(self, project_id: UUID, cursor: str | None = None, limit: int = 50) -> AuditPage: ...
```

### Responsibilities & Failure Behavior
- Records `event_id`, `project_id`, `actor_type` (`human | agent | system`), `actor_id`, `action`, `resource_type`, `resource_id`, `outcome` (`allowed | denied | approved | rejected | executed`), `metadata` (redacted of secrets), and `occurred_at` (UTC).
- Append-only: updates and deletes are disallowed by the protocol and database permissions.
