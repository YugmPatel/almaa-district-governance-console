import { RoleType } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8001";

export interface ApiIdentity {
  userId: string;
  role: RoleType;
}

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

export async function api<T>(
  path: string,
  options: RequestInit = {},
  identity?: ApiIdentity,
): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body) headers.set("Content-Type", "application/json");
  if (identity) {
    headers.set("X-User-Id", identity.userId);
    headers.set("X-Role-Type", identity.role);
  }
  const response = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new ApiError(response.status, body.detail ?? "Request failed");
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
