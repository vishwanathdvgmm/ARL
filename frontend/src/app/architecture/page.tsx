export default function ArchitecturePage() {
  return (
    <section aria-labelledby="arch-heading">
      <div className="page-header">
        <div>
          <h1 id="arch-heading" className="page-title">
            Architecture &amp; Phase 1 Scope
          </h1>
          <p className="page-description">
            AI Research Laboratory (ARL) is a free-first, local-first modular monolith with strict
            provenance, provider-independent model access, and isolated code execution.
          </p>
        </div>
      </div>

      <div className="grid">
        <article className="card">
          <h2 className="card-title">Implemented in Phase 1</h2>
          <ul>
            <li>Root monorepo workspace managed with uv (Python 3.12) and npm (Next.js).</li>
            <li>Typed Pydantic configuration with startup validation and secret redaction.</li>
            <li>Structured JSON logging with correlation context.</li>
            <li>ARL-owned ModelProvider protocol and deterministic mock provider.</li>
            <li>SQLAlchemy 2.x + Alembic baseline and FastAPI /health, /ready, /api/v1/version.</li>
          </ul>
        </article>

        <article className="card">
          <h2 className="card-title">Scheduled for Phases 2–7</h2>
          <ul>
            <li>Phase 2: ResearchProject workspace, CRUD API, and PostgreSQL job queue.</li>
            <li>Phase 3: OpenAlex, Crossref, and arXiv literature connectors.</li>
            <li>Phase 4: LangGraph agent runtime with human approval checkpoints.</li>
            <li>Phase 5: Isolated Docker ExecutionRunner and artifact store.</li>
            <li>Phases 6–7: Analysis, validation, manuscript export, and peer review.</li>
          </ul>
        </article>
      </div>
    </section>
  );
}
