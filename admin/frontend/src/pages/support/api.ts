import { apiClient } from '@/api/client';

export interface Submission {
  service: string;
  page: string;
  category: string;
  problem: string;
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
export interface Grants { attachments: boolean; autoFix: boolean }

async function get<T>(path: string): Promise<T> {
  return (await apiClient.get<{ data: T }>(path, { headers: { 'Cache-Control': 'no-store' } })).data.data;
}
const adminRoot = '/api/v1/admin/support';
export const supportApi = {
  list: () => get<Ticket[]>(`${adminRoot}/requests`),
  screenshot: (id: string) => get<{ screenshotBase64: string }>(`${adminRoot}/requests/${encodeURIComponent(id)}/screenshot`),
  reply: async (id: string, code: string, status: string) =>
    (await apiClient.post<{ data: Ticket }>(`${adminRoot}/requests/${encodeURIComponent(id)}/reply`, { code, status })).data.data,
  activeGrants: () => get<(Grants & { ownerKey: string })[]>(`${adminRoot}/accounts/grants`),
  resolveAccount: async (memberId: string) => (await apiClient.post<{ data: { ownerKey: string } }>(`${adminRoot}/accounts/resolve`, { memberId })).data.data,
  adminGrants: (key: string) => get<Grants>(`${adminRoot}/accounts/${encodeURIComponent(key)}/grants`),
  setGrants: async (key: string, grants: Grants) =>
    (await apiClient.put<{ data: Grants }>(`${adminRoot}/accounts/${encodeURIComponent(key)}/grants`, grants)).data.data,
};
