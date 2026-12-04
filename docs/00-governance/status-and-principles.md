# Governance, Status, and Product Principles

**Document status:** Approved baseline for Phase 1 implementation  
**Version:** 0.2.1  
**Last updated:** 2026-12-04

## Confirmed product decisions

| Topic                | Decision                                                          |
| -------------------- | ----------------------------------------------------------------- |
| Name                 | AI Research Laboratory (ARL)                                      |
| Distribution         | Open-source                                                       |
| Budget               | Free-first; no mandatory paid service                             |
| Initial domain       | AI and Machine Learning                                           |
| Extensibility        | Architecture must support other scientific disciplines            |
| Users                | Individuals, students, teams, universities, and professional labs |
| Deployment           | Hybrid: local single-user MVP; optional cloud & multi-user later  |
| Models               | Provider-independent interface (`ModelProvider`)                  |
| Sources              | Broad connector ecosystem (MVP: OpenAlex, Crossref, arXiv)        |
| Experiment execution | Isolated `ExecutionRunner` with resource limits and approval gates |
| Autonomy             | Assisted, supervised autonomous, and bounded autonomous modes     |
| IDE                  | Antigravity                                                       |
| Coding model         | User-selected Gemini 4 Hydrogen                                   |

## Explicit distinction: coding model vs runtime model

Gemini 4 Hydrogen is the user's selected coding model inside Antigravity. This does not imply that ARL can call that model from its own backend, nor that an API key, quota, or usage entitlement exists. Runtime model access is a separate configuration and provider integration concern.

## Product principles

### Scientific integrity

- A claim must be traceable to evidence or explicitly labelled as a hypothesis, inference, or unsupported statement.
- Experimental results must originate from recorded executions or user-supplied data, never model invention.
- Citation metadata must be validated and linked to source records.
- Novelty must be described as a search-supported assessment, not guaranteed as absolute.

### Reproducibility

- Store source code revision, environment lockfile, configuration, dataset identity/checksum, random seeds where applicable, model/provider identity, prompts or agent versions where permitted, and execution metadata.
- Separate raw observations from derived analyses.
- Preserve immutable run records; corrections create new versions or annotations.

### Human control

- Human approval is required for consequential actions such as external publication/submission, destructive operations, spending, credential use, and execution outside approved policies.
- Autonomous mode is bounded by user-configured policy, budget, and resource limits.

### Open-source and free-first

- Prefer permissively licensed dependencies, but review each dependency's actual license and transitive dependencies.
- Do not bundle copyrighted full text or datasets without rights.
- External free tiers are optional and can change; local/mock modes are mandatory.
- Project license: **Apache-2.0** (approved by owner; canonical `LICENSE` file included at repository root).

## Decision governance

- ADR = Architecture Decision Record.
- ADR states: Proposed, Accepted, Superseded, Rejected.
- A change to a major technology, trust boundary, data model, or public API requires an ADR.
- Requirement changes must update `requirements.md`, impacted design docs, and changelog.
- Each release must identify docs version, implementation status, and known gaps.

## Non-goals for the first release

- Guaranteed discovery of genuinely novel scientific findings.
- Fully autonomous submission or publication.
- Circumventing publisher paywalls or website access controls.
- Training foundation models.
- Running untrusted code directly on the API host.
- Multi-tenant enterprise deployment as an MVP requirement.
