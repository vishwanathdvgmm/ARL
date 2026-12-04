/** Typed API client for the ARL FastAPI backend (Phase 1 system endpoints). */

export interface HealthResponse {
  status: "ok";
  liveness: "ok";
}

export interface DatabaseStatus {
  ready: boolean;
  detail: string;
}

export interface ReadyResponse {
  status: "ready" | "unready";
  readiness: "ready" | "unready";
  database: DatabaseStatus;
}

export interface VersionResponse {
  name: string;
  version: string;
  environment: string;
  model_provider: string;
}

export interface EndpointResult<T> {
  ok: boolean;
  httpStatus: number | null;
  data: T | null;
  error: string | null;
}

export interface SystemStatusSnapshot {
  apiBaseUrl: string;
  checkedAt: string;
  health: EndpointResult<HealthResponse>;
  ready: EndpointResult<ReadyResponse>;
  version: EndpointResult<VersionResponse>;
}

const DEFAULT_TIMEOUT_MS = 5000;

export function getApiBaseUrl(): string {
  const configured = process.env.NEXT_PUBLIC_ARL_API_BASE_URL?.trim();
  const base = configured && configured.length > 0 ? configured : "http://localhost:8000";
  return base.replace(/\/+$/, "");
}

async function fetchJson<T>(
  path: string,
  options?: { allow503Body?: boolean; timeoutMs?: number }
): Promise<EndpointResult<T>> {
  const baseUrl = getApiBaseUrl();
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), options?.timeoutMs ?? DEFAULT_TIMEOUT_MS);

  try {
    const response = await fetch(`${baseUrl}${path}`, {
      method: "GET",
      headers: { Accept: "application/json" },
      cache: "no-store",
      signal: controller.signal,
    });

    const isExpected503 = Boolean(options?.allow503Body && response.status === 503);
    if (!response.ok && !isExpected503) {
      return {
        ok: false,
        httpStatus: response.status,
        data: null,
        error: `HTTP ${response.status} ${response.statusText}`.trim(),
      };
    }

    const data = (await response.json()) as T;
    return {
      ok: response.ok,
      httpStatus: response.status,
      data,
      error: null,
    };
  } catch (err) {
    const message =
      err instanceof Error
        ? err.name === "AbortError"
          ? "Request timed out while contacting ARL API."
          : err.message
        : "Unable to reach ARL API.";
    return {
      ok: false,
      httpStatus: null,
      data: null,
      error: message,
    };
  } finally {
    clearTimeout(timer);
  }
}

export async function fetchSystemSnapshot(): Promise<SystemStatusSnapshot> {
  const [health, ready, version] = await Promise.all([
    fetchJson<HealthResponse>("/health"),
    fetchJson<ReadyResponse>("/ready", { allow503Body: true }),
    fetchJson<VersionResponse>("/api/v1/version"),
  ]);

  return {
    apiBaseUrl: getApiBaseUrl(),
    checkedAt: new Date().toISOString(),
    health,
    ready,
    version,
  };
}
