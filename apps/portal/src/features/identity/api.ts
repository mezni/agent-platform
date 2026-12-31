const API = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";

export type User = { id: string; email: string; display_name: string };
export type ApiKey = { id: string; name: string; prefix: string; created_at: string; last_used_at: string | null; revoked_at: string | null };
export type Session = { access_token: string; token_type: string; user: User };

async function request<T>(path: string, token: string | null, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers,
    },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const identityApi = {
  login: (email: string, password: string) => request<Session>("/identity/login", null, { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (email: string, display_name: string, password: string) => request<Session>("/identity/register", null, { method: "POST", body: JSON.stringify({ email, display_name, password }) }),
  listKeys: (token: string) => request<ApiKey[]>("/identity/api-keys", token),
  createKey: (token: string, name: string) => request<{ id: string; name: string; prefix: string; api_key: string; created_at: string }>("/identity/api-keys", token, { method: "POST", body: JSON.stringify({ name }) }),
  revokeKey: (token: string, id: string) => request<void>(`/identity/api-keys/${id}`, token, { method: "DELETE" }),
};
