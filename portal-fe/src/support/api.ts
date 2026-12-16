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
  submission: Submission;
  title?: string | null;
  body?: string | null;
  hasScreenshot?: boolean;
  status: string;
  createdAt: string;
  reply: string | null;
}
export interface TextLimits { titleMax: number; bodyMax: number }
export interface WriteLimits { minute: number; hour: number; day: number }
export interface Capabilities {
  textEnabled?: boolean;
  attachments?: boolean;
  limits?: Record<string, TextLimits>;
  writeLimits?: WriteLimits;
}

async function get<T>(path: string): Promise<T> {
  return (await apiClient.get<{ data: T }>(path, { headers: { 'Cache-Control': 'no-store' } })).data.data;
}
const root = '/api/v1/support';
export const supportApi = {
  capabilities: () => get<Capabilities>(`${root}/capabilities`),
  list: () => get<Ticket[]>(`${root}/requests`),
  screenshot: (id: string) => get<{ screenshotBase64: string }>(`${root}/requests/${encodeURIComponent(id)}/screenshot`),
  detail: (id: string) => get<Ticket>(`${root}/requests/${encodeURIComponent(id)}`),
  submit: async (input: Submission) => (await apiClient.post<{ data: Ticket }>(`${root}/requests`, input)).data.data,
};
