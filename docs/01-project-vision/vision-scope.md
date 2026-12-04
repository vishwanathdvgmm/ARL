# Project Vision and Scope

## Vision

Build an open-source AI Research Laboratory that helps researchers move from a research question to an evidence-backed, reproducible, critically reviewed research output.

ARL is a workflow and provenance platform. It coordinates researchers, AI agents, data sources, experiments, analysis tools, and writing workflows. It does not replace scientific judgement or guarantee correctness.

## Target users

1. Individual researchers and students.
2. Research teams and university laboratories.
3. Professional research groups.
4. Maintainers and developers extending research-domain capabilities.

## Lifecycle coverage

1. Research ideation and problem framing.
2. Literature discovery and synthesis.
3. Gap analysis and hypothesis development.
4. Methodology and experiment planning.
5. Dataset discovery, ingestion, and governance.
6. Code generation and experiment execution.
7. Result analysis and statistical validation.
8. Reproducibility and evidence audit.
9. Manuscript drafting and citation management.
10. Internal peer review and revision.
11. Submission package preparation.

## Scope by release

### Foundation release (this document set)

- Product requirements and architecture.
- Technology and security decisions.
- Data and agent contracts.
- Roadmap and coding-agent rules.

### MVP

- Single-user local-first workspace.
- Research project creation and lifecycle tracking.
- Deterministic mock model provider.
- One real model adapter selected by configuration.
- Literature connectors for OpenAlex, Crossref, and arXiv where access is available.
- Normalised paper metadata, DOI deduplication, and source provenance.
- Basic research brief and evidence-linked literature synthesis.
- Human approval checkpoints.
- Experiment plans and manual or safe sample execution.
- Local experiment records and artifacts.
- Initial manuscript export to Markdown and LaTeX.
- Testable setup with `uv` and a documented local database profile.

### Later releases

- Multi-user organisations and role-based access.
- More publisher and domain connectors (including Semantic Scholar, PubMed, IEEE, and ACM).
- Distributed workers and durable workflow service.
- Hardened remote execution pools.
- Advanced statistical and ML evaluation.
- Peer-review simulation and revision management.
- Additional scientific domains.
- Cloud deployment profiles and horizontal scaling.

## Success criteria

The MVP is successful when a user can:

- create a research workspace;
- enter a question and define scope;
- retrieve and deduplicate literature from enabled sources;
- inspect evidence and provenance for generated summaries;
- create a research plan and approval checkpoints;
- execute a controlled example experiment through the runner interface;
- inspect run metadata and artifacts;
- generate a draft manuscript whose references resolve to stored source records;
- export the project with enough metadata for another environment to reproduce the supported experiment.

## Product boundary

ARL assists research. The responsible researcher remains accountable for:

- research ethics and approvals;
- data-use rights and privacy;
- correctness of scientific interpretation;
- authorship and disclosure requirements;
- final publication and submission decisions.
