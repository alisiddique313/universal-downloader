const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type MediaType = "video" | "audio";

export interface FormatInfo {
  format_id: string;
  label: string;
  ext: string;
  resolution?: string | null;
  fps?: number | null;
  filesize_approx?: number | null;
  acodec?: string | null;
  vcodec?: string | null;
  abr?: number | null;
  type: MediaType;
}

export interface InfoResponse {
  success: boolean;
  platform: string;
  title: string;
  thumbnail?: string | null;
  duration?: number | null;
  uploader?: string | null;
  formats: FormatInfo[];
}

export interface DownloadResponse {
  success: boolean;
  job_id: string;
}

export type JobStatus =
  | "queued"
  | "processing"
  | "completed"
  | "failed"
  | "expired";

export interface JobStatusResponse {
  job_id: string;
  status: JobStatus;
  progress: number;
  speed?: string | null;
  eta?: string | null;
  error?: string | null;
  download_url?: string | null;
  filename?: string | null;
  filesize?: number | null;
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = "Something went wrong. Please try again.";
    try {
      const body = await res.json();
      if (body?.detail) message = body.detail;
      else if (body?.error) message = body.error;
    } catch {
      // ignore parse errors, use default message
    }
    throw new ApiError(message, res.status);
  }
  return res.json();
}

export async function fetchMediaInfo(url: string): Promise<InfoResponse> {
  const res = await fetch(`${API_URL}/api/info`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  return handleResponse<InfoResponse>(res);
}

export async function startDownload(params: {
  url: string;
  type: MediaType;
  format: string;
  quality?: string;
}): Promise<DownloadResponse> {
  const res = await fetch(`${API_URL}/api/download`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  return handleResponse<DownloadResponse>(res);
}

export async function getJobStatus(jobId: string): Promise<JobStatusResponse> {
  const res = await fetch(`${API_URL}/api/download/${jobId}`);
  return handleResponse<JobStatusResponse>(res);
}

export function getFileUrl(jobId: string): string {
  return `${API_URL}/api/files/${jobId}`;
}

export async function cancelDownload(jobId: string): Promise<void> {
  await fetch(`${API_URL}/api/download/${jobId}`, { method: "DELETE" });
}

export function formatBytes(bytes?: number | null): string {
  if (!bytes || bytes <= 0) return "";
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let unitIndex = 0;
  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex++;
  }
  return `${value.toFixed(value >= 10 || unitIndex === 0 ? 0 : 1)} ${units[unitIndex]}`;
}

export function formatDuration(seconds?: number | null): string {
  if (!seconds || seconds <= 0) return "";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = Math.floor(seconds % 60);
  if (h > 0) {
    return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  }
  return `${m}:${String(s).padStart(2, "0")}`;
}

/**
 * Very permissive client-side URL sanity check — the backend performs the
 * authoritative validation (including SSRF protection). This is purely for
 * fast UX feedback.
 */
export function looksLikeUrl(value: string): boolean {
  try {
    const parsed = new URL(value.trim());
    return parsed.protocol === "http:" || parsed.protocol === "https:";
  } catch {
    return false;
  }
}
