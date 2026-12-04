# ADR-0005: Isolated Experiment Execution

- **Status:** Accepted baseline; runtime implementation pending
- **Date:** 2026-12-04

## Context

ARL may execute model-generated or user-supplied research code. Such code is untrusted and must not execute inside the API process or have unrestricted host access.

## Decision

Create a runner interface and implement a Docker-based Linux runner as the initial target. Apply non-root execution, resource limits, bounded input/output mounts, network-deny-by-default, no Docker socket mount, and explicit approval policies. A no-runner mode must fail closed rather than execute code on the host.

## Consequences

- Windows local execution depends on Docker Desktop/WSL2 Linux containers.
- A container is not treated as a complete boundary against hostile workloads.
- Stronger isolation (e.g. gVisor or remote hardened workers) requires separate validation and later ADR.
- Runner images, policies, and artifacts must be versioned and recorded.
