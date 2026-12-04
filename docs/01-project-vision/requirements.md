# Product Requirements

**Priority notation:** P0 = MVP blocker; P1 = important follow-up; P2 = later capability.

## Functional requirements

### Workspace and research lifecycle

- **FR-001 (P0):** Users can create, view, update, archive, and export research projects.
- **FR-002 (P0):** Each project stores a research question, domain, objectives, scope, status, owner, and timestamps.
- **FR-003 (P0):** A project exposes lifecycle stages and records stage transitions.
- **FR-004 (P0):** Each consequential stage can require an explicit human approval.

### Literature and evidence

- **FR-010 (P0):** The system supports pluggable scholarly-source connectors.
- **FR-011 (P0):** The first MVP source adapters target OpenAlex, Crossref, and arXiv, subject to current terms and availability.
- **FR-012 (P0):** Paper records store source identifiers, DOI where present, title, authors, abstract, publication metadata, landing URL, access status, and provenance.
- **FR-013 (P0):** Deduplication uses DOI first, then conservative metadata matching; uncertain matches remain reviewable.
- **FR-014 (P0):** Evidence-backed generated content links claims to source records and, where available, page/section/snippet locators.
- **FR-015 (P1):** Users can attach legally obtained PDFs and extract text with page-level locators.
- **FR-016 (P1):** Connector throttling, retry, caching, and source-specific attribution are configurable.
- **FR-017 (P1):** Semantic Scholar and PubMed connectors are added after the MVP connector baseline.

### Agents and models

- **FR-020 (P0):** All runtime model requests pass through an ARL-owned provider interface.
- **FR-021 (P0):** A deterministic mock provider enables tests and local demos without API credentials.
- **FR-022 (P0):** Each agent declares inputs, outputs, tools, permissions, timeouts, and failure behaviour.
- **FR-023 (P0):** Agent state and execution events are persisted.
- **FR-024 (P0):** Agent outputs distinguish sourced facts, interpretations, hypotheses, and unsupported statements.
- **FR-025 (P1):** Multiple model providers and local OpenAI-compatible endpoints can be configured.
- **FR-026 (P1):** Model routing, fallback, and per-project budgets are supported without coupling domain code to a vendor.

### Research planning and experiments

- **FR-030 (P0):** Users can create a methodology and experiment plan with hypotheses, variables, datasets, baselines, metrics, and acceptance criteria.
- **FR-031 (P0):** The system records experiment configuration, code revision, environment identity, seeds, start/end times, status, and artifacts.
- **FR-032 (P0):** Generated code is never executed inside the API process.
- **FR-033 (P0):** Execution requests pass through a policy-enforcing runner interface.
- **FR-034 (P0):** Runner policies support CPU, memory, wall-clock, process, disk, and network restrictions where the runtime supports them.
- **FR-035 (P0):** Risky operations require approval or are denied by default.
- **FR-036 (P1):** MLflow can be used as an experiment tracking adapter.
- **FR-037 (P1):** Remote execution workers can be registered without changing the research domain model.

### Analysis, writing, review

- **FR-040 (P0):** Results and derived analyses are linked to originating experiment runs and input datasets.
- **FR-041 (P0):** Manuscript sections can link claims to evidence records.
- **FR-042 (P0):** References are generated from validated bibliographic metadata, not invented by the model.
- **FR-043 (P1):** Manuscripts can be exported to Markdown and LaTeX.
- **FR-044 (P1):** Reviewer agents can produce structured critiques linked to manuscript versions and evidence.
- **FR-045 (P2):** Venue-specific formatting and submission checklists are configurable.

### Autonomy

- **FR-050 (P0):** Assisted mode requires the human to initiate actions.
- **FR-051 (P0):** Supervised mode can execute pre-approved low-risk actions and pauses at approval gates.
- **FR-052 (P1):** Bounded autonomous mode operates only within explicit policy, resource, time, and cost budgets.
- **FR-053 (P0):** All approval decisions and autonomous actions are audit logged.

## Non-functional requirements

- **NFR-001:** Local core operation must not require a paid service.
- **NFR-002:** A clean setup must be reproducible from committed manifests and lockfiles.
- **NFR-003:** API handlers must not wait synchronously for long-running research workflows.
- **NFR-004:** All network calls have timeouts, bounded retries, and source/provider-aware rate limits.
- **NFR-005:** Secrets are stored outside source control and redacted from logs.
- **NFR-006:** Data ownership and export are first-class; users can export project records and artifacts.
- **NFR-007:** Every research run has a stable identifier and provenance trail.
- **NFR-008:** The system supports Windows development through documented WSL2/Docker paths where needed, while keeping core Python development cross-platform.
- **NFR-009:** Core tests run without external API keys or uncontrolled internet access.
- **NFR-010:** Accessibility, keyboard navigation, and readable error messages are required for the web UI.
- **NFR-011:** Architecture must permit new scientific domains and connectors without rewriting the core lifecycle.
- **NFR-012:** The platform must degrade gracefully when an external source or model provider is unavailable.

## Acceptance criteria for the first vertical slice

- A developer can create the environment using the documented `uv` workflow.
- The API starts and exposes health and version endpoints.
- A user can create and retrieve a research project.
- Project data persists across API restarts.
- The mock model provider returns deterministic outputs.
- Tests pass without network access or API secrets.
- No agent or API route can execute arbitrary code.
