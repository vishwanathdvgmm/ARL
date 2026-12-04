"use client";

import { useCallback, useEffect, useState } from "react";

import { fetchSystemSnapshot, getApiBaseUrl, type SystemStatusSnapshot } from "@/lib/api";

export function SystemStatusDashboard() {
  const [snapshot, setSnapshot] = useState<SystemStatusSnapshot | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const loadStatus = useCallback(async () => {
    setLoading(true);
    const result = await fetchSystemSnapshot();
    setSnapshot(result);
    setLoading(false);
  }, []);

  useEffect(() => {
    void loadStatus();
  }, [loadStatus]);

  const apiBaseUrl = snapshot?.apiBaseUrl ?? getApiBaseUrl();
  const backendUnreachable =
    snapshot !== null &&
    !snapshot.health.ok &&
    snapshot.health.httpStatus === null &&
    !snapshot.version.ok;

  return (
    <section aria-labelledby="dashboard-heading">
      <div className="page-header">
        <div>
          <h1 id="dashboard-heading" className="page-title">
            System Status Dashboard
          </h1>
          <p className="page-description">
            Live verification of ARL API liveness (<code>/health</code>), PostgreSQL readiness (
            <code>/ready</code>), and active runtime metadata (<code>/api/v1/version</code>).
          </p>
        </div>
        <button
          type="button"
          className="btn"
          onClick={() => void loadStatus()}
          disabled={loading}
        >
          {loading ? "Checking..." : "Refresh status"}
        </button>
      </div>

      <div aria-live="polite">
        {loading && snapshot === null && (
          <div className="banner" role="status">
            Contacting ARL backend at <code>{apiBaseUrl}</code>...
          </div>
        )}

        {backendUnreachable && (
          <div className="banner banner-err" role="alert">
            <strong>Backend unavailable:</strong> Unable to reach ARL API at{" "}
            <code>{apiBaseUrl}</code>. Start the FastAPI server and verify{" "}
            <code>NEXT_PUBLIC_ARL_API_BASE_URL</code>.
          </div>
        )}

        {snapshot !== null &&
          !backendUnreachable &&
          snapshot.ready.data?.readiness === "unready" && (
            <div className="banner banner-warn" role="status">
              <strong>API is alive, database is unready:</strong>{" "}
              {snapshot.ready.data.database.detail}
            </div>
          )}
      </div>

      <div className="grid">
        <article className="card" aria-labelledby="liveness-title">
          <div className="card-header">
            <h2 id="liveness-title" className="card-title">
              API Liveness
            </h2>
            {snapshot === null ? (
              <span className="badge badge-warn">Checking</span>
            ) : snapshot.health.ok ? (
              <span className="badge badge-ok">Healthy</span>
            ) : (
              <span className="badge badge-err">Unavailable</span>
            )}
          </div>
          {snapshot?.health.data ? (
            <dl className="kv-list">
              <dt>Status</dt>
              <dd>{snapshot.health.data.status}</dd>
              <dt>Liveness</dt>
              <dd>{snapshot.health.data.liveness}</dd>
              <dt>HTTP</dt>
              <dd>{snapshot.health.httpStatus}</dd>
            </dl>
          ) : (
            <p className="meta-line">
              {snapshot?.health.error ?? "Waiting for /health response..."}
            </p>
          )}
        </article>

        <article className="card" aria-labelledby="readiness-title">
          <div className="card-header">
            <h2 id="readiness-title" className="card-title">
              Database Readiness
            </h2>
            {snapshot === null ? (
              <span className="badge badge-warn">Checking</span>
            ) : snapshot.ready.data?.database.ready ? (
              <span className="badge badge-ok">Ready</span>
            ) : snapshot.ready.data ? (
              <span className="badge badge-warn">Unready (503)</span>
            ) : (
              <span className="badge badge-err">Unavailable</span>
            )}
          </div>
          {snapshot?.ready.data ? (
            <dl className="kv-list">
              <dt>Readiness</dt>
              <dd>{snapshot.ready.data.readiness}</dd>
              <dt>PostgreSQL</dt>
              <dd>{snapshot.ready.data.database.ready ? "connected" : "disconnected"}</dd>
              <dt>Detail</dt>
              <dd>{snapshot.ready.data.database.detail}</dd>
            </dl>
          ) : (
            <p className="meta-line">
              {snapshot?.ready.error ?? "Waiting for /ready response..."}
            </p>
          )}
        </article>

        <article className="card" aria-labelledby="version-title">
          <div className="card-header">
            <h2 id="version-title" className="card-title">
              Application Version
            </h2>
            {snapshot === null ? (
              <span className="badge badge-warn">Checking</span>
            ) : snapshot.version.ok ? (
              <span className="badge badge-ok">Online</span>
            ) : (
              <span className="badge badge-err">Unavailable</span>
            )}
          </div>
          {snapshot?.version.data ? (
            <dl className="kv-list">
              <dt>Service</dt>
              <dd>{snapshot.version.data.name}</dd>
              <dt>Version</dt>
              <dd>{snapshot.version.data.version}</dd>
              <dt>Environment</dt>
              <dd>{snapshot.version.data.environment}</dd>
              <dt>Model provider</dt>
              <dd>{snapshot.version.data.model_provider}</dd>
            </dl>
          ) : (
            <p className="meta-line">
              {snapshot?.version.error ?? "Waiting for /api/v1/version response..."}
            </p>
          )}
        </article>
      </div>

      <section className="card" aria-labelledby="phase1-scope-title">
        <h2 id="phase1-scope-title" className="card-title">
          Phase 1 Foundation Status
        </h2>
        <p className="page-description">
          This workspace currently exposes the Phase 1 infrastructure foundation (configuration,
          structured logging, deterministic mock model provider, PostgreSQL/Alembic baseline, and
          system health/version endpoints). Research projects, literature connectors, agent
          workflows, and isolated experiment execution are scheduled for Phases 2–5.
        </p>
        <p className="meta-line">
          API target: <code>{apiBaseUrl}</code>
          {snapshot ? ` • Last checked: ${snapshot.checkedAt}` : ""}
        </p>
      </section>
    </section>
  );
}
