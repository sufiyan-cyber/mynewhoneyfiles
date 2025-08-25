const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:4000';

async function request(path: string, opts: RequestInit = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  const ct = res.headers.get('content-type') || '';
  if (ct.includes('application/json')) return res.json();
  return res;
}

export const api = {
  me: () => request('/auth/me'),
  logout: () => request('/auth/logout', { method: 'POST' }),
  devLogin: () => request('/auth/dev-login', { method: 'POST' }),
  listFiles: () => request('/api/files'),
  listIntrusions: () => request('/api/files/_intrusions'),
  uploadFiles: async (files: File[]) => {
    const form = new FormData();
    files.forEach(f => form.append('files', f));
    const res = await fetch(`${API_BASE}/api/files`, {
      method: 'POST',
      credentials: 'include',
      body: form
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  downloadFile: async (id: string) => {
    const res = await fetch(`${API_BASE}/api/files/${id}/download`, {
      method: 'GET',
      credentials: 'include'
    });
    if (!res.ok) throw new Error(await res.text());
    return res;
  }
};

export const OAUTH_URL = `${API_BASE}/auth/google`;
