# Research Lifecycle Workflow

## Lifecycle state machine

```mermaid
stateDiagram-v2
    [*] --> Idea
    Idea --> Scoping
    Scoping --> LiteratureReview
    LiteratureReview --> GapAssessment
    GapAssessment --> Hypothesis
    Hypothesis --> Methodology
    Methodology --> ExperimentReady
    ExperimentReady --> ExperimentRunning
    ExperimentRunning --> Analysis
    ExperimentRunning --> ExperimentReady: Failed or re-run
    ExperimentRunning --> Methodology: Revise design
    Analysis --> Validation
    Validation --> Writing
    Writing --> InternalReview
    InternalReview --> Revision
    Revision --> Validation
    InternalReview --> SubmissionReady
    SubmissionReady --> Archived
```

### Separation of Project, Job, and Run States

- **Project lifecycle (`ProjectLifecycleStatus`):** Tracks the scientific stage of the `ResearchProject` (`idea`, `scoping`, `literature_review`, `gap_assessment`, `hypothesis`, `methodology`, `experiment_ready`, `experiment_running`, `analysis`, `validation`, `writing`, `internal_review`, `revision`, `submission_ready`, `archived`).
- **Execution/Workflow states:** `queued`, `leased`, `running`, `awaiting_approval` (including `NeedsHumanInput` / `Blocked` workflow pauses), `succeeded`, `failed`, `timed_out`, `cancelled`, and `rejected` are tracked on `Job`, `ApprovalRequest`, and `ExperimentRun`—not mixed into `ProjectLifecycleStatus`.
- Transitions are recorded with actor, timestamp, reason, and artifact references in `AuditEvent`.

## Stage gates

### Gate 1 — Research brief

Required:

- research question;
- motivation and scope;
- target domain;
- constraints;
- intended contribution type;
- user approval.

### Gate 2 — Literature evidence

Required:

- reproducible search queries and timestamps;
- source list and deduplication outcomes;
- screening rationale;
- evidence map;
- known coverage gaps;
- rights/access notes for full text.

### Gate 3 — Hypothesis and methodology

Required:

- falsifiable hypothesis or explicit exploratory design;
- variables and operational definitions;
- datasets and permissions;
- baselines and metrics;
- threats to validity;
- experiment acceptance criteria;
- human approval.

### Gate 4 — Experiment execution

Required:

- code and environment identity;
- dataset identity/checksum;
- run configuration and seed;
- runner policy;
- resource budget;
- approval if risk policy requires it.

### Gate 5 — Analysis and validation

Required:

- raw outputs preserved;
- statistical method and assumptions;
- uncertainty and limitations;
- comparison to baselines;
- reproducibility check;
- unresolved anomalies.

### Gate 6 — Manuscript and review

Required:

- each substantive claim linked to evidence;
- all references validated;
- result tables linked to run records;
- limitations and ethics statements;
- reviewer findings and revision history.

### Gate 7 — Submission preparation

Required:

- venue requirements checked;
- author list and disclosures confirmed by humans;
- licensing and data statements checked;
- final human approval.

## Autonomy modes and approval mechanics

### Assisted (`assisted` — default)

The system recommends and drafts. The user initiates each material action, stage transition, and experiment run.

### Supervised autonomous (`supervised_autonomous`)

The system may perform **pre-authorised low-risk actions** automatically:
- read-only scholarly metadata searches within configured connector rate limits;
- DOI normalisation, deduplication, and evidence-map indexing;
- drafting research briefs, summaries, or manuscript sections as non-final versions.

It **must pause** (`Job.status = awaiting_approval` + `ApprovalRequest`) at Gates 1, 3, 4 (when runner policy requires approval or network/high-risk packages are requested), and 7, as well as on budget thresholds, policy denials, or low-confidence critical decisions.

### Bounded autonomous (`bounded_autonomous`)

The system operates only within an explicit `ProjectBudget` (`max_tokens`, `max_cost_usd`, `max_wall_clock_seconds`, `max_runner_runs`) and `RunnerPolicy`. It must stop immediately on budget exhaustion, policy conflict, or low-confidence critical decision, and still requires human approval for external submission/publication, network-enabled execution, or paid-usage overrides.

### Approval-to-Resume Flow

1. When an agent graph hits a gate, LangGraph persists a checkpoint (`thread_id`), sets `Job.status = awaiting_approval`, and creates an `ApprovalRequest` (with optional `expires_at`).
2. Submitting `POST /api/v1/projects/{project_id}/approvals/{approval_id}/decision` records the `AuditEvent` and enqueues a `workflow_resume` job for the `worker` (if approved) or marks the job `cancelled`/`failed` (if rejected/expired).

No mode can bypass system security policy or legal/ethical restrictions.
