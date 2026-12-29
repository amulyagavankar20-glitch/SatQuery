import {
  healthSchema,
  ingestResponseSchema,
  jobViewSchema,
  modelsSchema,
  type IngestResponse,
  type JobView,
} from "./schema";

// Relative URLs use the Vite proxy in development and same-origin Nginx in prod.
// Set VITE_API_BASE only when serving the UI and API from separate origins.
export const API_BASE = import.meta.env.VITE_API_BASE ?? "";

export function apiUrl(path: string): string {
  if (path.startsWith("http")) return path;
  return `${API_BASE}${path.startsWith("/") ? path : `/${path}`}`;
}

async function parseError(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    if (body && typeof body === "object" && "detail" in body) {
      const detail = (body as { detail: unknown }).detail;
      if (typeof detail === "string") return detail;
      return JSON.stringify(detail);
    }
  } catch {
    /* ignore */
  }
  return `${response.status} ${response.statusText}`;
}

export async function login(email: string, password: string): Promise<void> {
  const form = new URLSearchParams({ username: email, password });
  const response = await fetch(apiUrl("/api/v1/auth/login"), {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form,
  });
  if (!response.ok) throw new Error(await parseError(response));
}

export async function register(email: string, password: string): Promise<void> {
  const form = new URLSearchParams({ username: email, password });
  const response = await fetch(apiUrl("/api/v1/auth/register"), {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form,
  });
  if (!response.ok) throw new Error(await parseError(response));
}

export async function fetchHealth() {
  const response = await fetch(apiUrl("/health"));
  if (!response.ok) throw new Error(await parseError(response));
  return healthSchema.parse(await response.json());
}

export async function fetchModels() {
  const response = await fetch(apiUrl("/models"));
  if (!response.ok) throw new Error(await parseError(response));
  return modelsSchema.parse(await response.json());
}

export async function ingestRasters(files: File[], sensor?: string, query = ""): Promise<IngestResponse> {
  const form = new FormData();
  for (const file of files) form.append("files", file);
  if (sensor && sensor.trim()) form.append("sensor", sensor.trim());
  if (query) form.append("query", query);
  const response = await fetch(apiUrl("/ingest"), { method: "POST", body: form });
  if (!response.ok) throw new Error(await parseError(response));
  return ingestResponseSchema.parse(await response.json());
}

export async function runJob(jobId: string, query: string, activeSlot?: string, mode?: string) {
  const payload: Record<string, unknown> = { job_id: jobId, query };
  if (activeSlot) payload.active_slot = activeSlot;
  if (mode) payload.mode = mode;
  const response = await fetch(apiUrl("/run"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(await parseError(response));
  return (await response.json()) as { job_id: string; session_id: string; status: string };
}

export async function fetchJob(jobId: string): Promise<JobView> {
  const response = await fetch(apiUrl(`/jobs/${jobId}`));
  if (!response.ok) throw new Error(await parseError(response));
  return jobViewSchema.parse(await response.json());
}

export async function downloadExport(jobId: string, format: "geojson" | "kml") {
  const response = await fetch(apiUrl(`/jobs/${jobId}/export.${format}`));
  if (!response.ok) throw new Error(await parseError(response));
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `satquery-${jobId}.${format === "geojson" ? "geojson" : "kml"}`;
  anchor.click();
  URL.revokeObjectURL(url);
}
