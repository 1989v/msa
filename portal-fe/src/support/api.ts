import { apiClient } from '../shell/apiClient';

export interface Submission {
  service: string;
  page: string;
  category: string;
  problem: string;
  title?: string;
  body?: string;
  screenshotBase64?: string;
  screenshotExtension?: 'png' | 'jpg' | 'jpeg';
}
export interface Ticket {
  id: string;
  ownerKey: string;
  submission: Submission;
  title?: string | null;
  body?: string | null;
  hasScreenshot?: boolean;
  status: string;
  createdAt: string;
  reply: string | null;
  analysis: string | null;
}
export interface TextLimits { titleMax: number; bodyMax: number }
export interface WriteLimits { minute: number; hour: number; day: number }
export interface Capabilities {
  textEnabled?: boolean;
  attachments?: boolean;
  limits?: Record<string, TextLimits>;
  writeLimits?: WriteLimits;
}
export interface Grants { attachments: boolean; autoFix: boolean }

async function get<T>(path: string): Promise<T> {
  return (await apiClient.get<{ data: T }>(path, { headers: { 'Cache-Control': 'no-store' } })).data.data;
}
const root = '/api/v1/support';
const adminRoot = '/api/v1/admin/support';
export const supportApi = {
  capabilities: () => get<Capabilities>(`${root}/capabilities`),
  list: (admin: boolean) => get<Ticket[]>(`${admin ? adminRoot : root}/requests`),
  screenshot: (id: string, admin: boolean) => get<{ screenshotBase64: string }>(`${admin ? adminRoot : root}/requests/${encodeURIComponent(id)}/screenshot`),
  detail: (id: string) => get<Ticket>(`${root}/requests/${encodeURIComponent(id)}`),
  submit: async (input: Submission) => (await apiClient.post<{ data: Ticket }>(`${root}/requests`, input)).data.data,
  reply: async (id: string, code: string, status: string) =>
    (await apiClient.post<{ data: Ticket }>(`${adminRoot}/requests/${encodeURIComponent(id)}/reply`, { code, status })).data.data,
  activeGrants: () => get<(Grants & { ownerKey: string })[]>(`${adminRoot}/accounts/grants`),
  resolveAccount: async (memberId: string) => (await apiClient.post<{ data: { ownerKey: string } }>(`${adminRoot}/accounts/resolve`, { memberId })).data.data,
  adminGrants: (key: string) => get<Grants>(`${adminRoot}/accounts/${encodeURIComponent(key)}/grants`),
  setGrants: async (key: string, grants: Grants) =>
    (await apiClient.put<{ data: Grants }>(`${adminRoot}/accounts/${encodeURIComponent(key)}/grants`, grants)).data.data,
};
