import type { BusinessDocument, DashboardData, UploadedDoc } from './types';
const BASE = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) }, ...init,
  });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try { const body = await res.json(); detail = body.detail || detail; } catch { /* keep default */ }
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  health: () => request<{ status: string; demo_mode: boolean; model: string }>('/api/health'),
  dashboard: () => request<DashboardData>('/api/dashboard'),
  generate: (kind: string, payload: Record<string, string>) =>
    request<BusinessDocument>(`/api/generate/${kind}`, { method: 'POST', body: JSON.stringify(payload) }),
  documents: () => request<BusinessDocument[]>('/api/documents'),
  updateDocument: (id: number, payload: Partial<BusinessDocument>) =>
    request<BusinessDocument>(`/api/documents/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteDocument: (id: number) => request<void>(`/api/documents/${id}`, { method: 'DELETE' }),
  exportUrl: (id: number, format: string) => `${BASE}/api/documents/${id}/export?format=${format}`,
  uploads: () => request<UploadedDoc[]>('/api/uploads'),
  upload: async (file: File): Promise<UploadedDoc> => {
    const form = new FormData(); form.append('file', file);
    const res = await fetch(`${BASE}/api/uploads`, { method: 'POST', body: form });
    if (!res.ok) { const b = await res.json().catch(() => ({})); throw new Error(b.detail || 'Upload failed'); }
    return res.json();
  },
  ask: (id: number, question: string) =>
    request<{ answer: string; excerpts: string[]; missing_information: string[]; demo_mode: boolean; grounded: boolean }>(
      `/api/uploads/${id}/ask`, { method: 'POST', body: JSON.stringify({ question }) }),
};
