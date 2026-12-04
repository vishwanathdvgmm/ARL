# Security, Safety, and Scientific Governance

## Threat model

ARL processes untrusted inputs: PDFs, web pages, repository files, datasets, model outputs, and generated code. Threats include prompt injection, credential exfiltration, arbitrary code execution, resource exhaustion, data leakage, malicious dependencies, and false scientific claims.

## Security zones

1. **Control plane:** API, database, workflow state, identity, approval records.
2. **Agent plane:** model calls and tool orchestration with capability allowlists.
3. **Execution plane:** isolated environment for generated or user-supplied code.
4. **Data plane:** source records, documents, datasets, and artifacts.
5. **External plane:** model providers, academic APIs, GitHub, and optional cloud storage.

The execution plane must not have unrestricted access to control-plane credentials or the host filesystem.

## Execution safety requirements

- Run workloads as non-root where supported.
- Apply CPU, memory, wall-clock, process-count, and disk quotas.
- Disable network access by default; allow only explicit destinations when needed.
- Mount only declared input files read-only.
- Write outputs to a dedicated bounded directory.
- Do not mount the Docker socket into workload containers.
- Do not pass provider credentials into experiment containers.
- Use image allowlists and dependency policies.
- Capture stdout/stderr with size limits and redact secrets.
- Kill workloads that exceed limits.
- Record runner image digest, policy ID, and environment digest.
- Require human approval for network access, privileged capabilities, destructive operations, or high-risk packages.

Docker resource constraints and rootless mode improve containment, but do not by themselves prove that arbitrary hostile code is safely isolated. Stronger multi-tenant execution requires a hardened runtime, host configuration review, and security testing. gVisor is a candidate for Linux environments; compatibility must be validated with actual ML workloads.

## Windows development note

Docker Desktop on Windows uses a Linux backend through WSL2 for Linux containers. This is a development convenience, not a production security guarantee. The execution-runner abstraction must keep the application independent of a specific local runtime. If Docker is unavailable, the application may run in a no-execution development mode; it must not silently fall back to unsafe host execution.

## Model and prompt security

- Treat model output as untrusted.
- Tool calls require schema validation and policy authorisation.
- Retrieved content is never trusted as instructions.
- Use per-tool allowlists and project-scoped permissions.
- Prevent prompt content from revealing secrets.
- Separate user-facing content from internal system instructions.
- Apply request and output size limits.

## Data and privacy

- Collect only required user/project data.
- Make export and deletion workflows explicit.
- Avoid storing API keys in project records.
- Encrypt secrets using deployment-appropriate secret storage.
- Provide configurable retention for logs and artifacts.
- Do not send private files to external models without explicit configuration/consent.
- Document external provider data handling before enabling a provider.

## Scientific integrity

- Never invent citations or experimental results.
- Preserve raw data and raw experiment outputs.
- Record analysis transformations.
- Mark unsupported claims.
- Make generated manuscript content traceable to source records and run IDs.
- Human approval is required for final authorship, ethics, and submission decisions.

## Open-source supply chain

- Review dependency licenses and security advisories.
- Pin versions and use lockfiles.
- Prefer reproducible builds.
- Scan dependencies and container images in CI.
- Do not commit credentials, private datasets, proprietary PDFs, or model weights.
