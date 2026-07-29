import axios from "axios";
import type {
  Meeting,
  MeetingListItem,
  Analysis,
  TranscriptSegment,
  EmailDraft,
  IntegrationsStatus,
  ActionItem,
  ConflictItem,
} from "../types";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const api = axios.create({ baseURL: API_URL });

export async function submitTranscriptText(transcript: string, title?: string): Promise<Meeting> {
  const { data } = await api.post("/api/meetings/transcript", { transcript, title });
  return data;
}

export async function submitTranscriptFile(file: File, title?: string): Promise<Meeting> {
  const form = new FormData();
  form.append("file", file);
  if (title) form.append("title", title);
  const { data } = await api.post("/api/meetings/transcript/upload", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function listMeetings(): Promise<MeetingListItem[]> {
  const { data } = await api.get("/api/meetings");
  return data;
}

export async function getMeeting(id: string): Promise<Meeting> {
  const { data } = await api.get(`/api/meetings/${id}`);
  return data;
}

export async function getAnalysis(id: string): Promise<Analysis> {
  const { data } = await api.get(`/api/meetings/${id}/analysis`);
  return data;
}

export async function getTranscript(id: string): Promise<TranscriptSegment[]> {
  const { data } = await api.get(`/api/meetings/${id}/transcript`);
  return data;
}

export async function approveAction(actionId: string): Promise<ActionItem> {
  const { data } = await api.post(`/api/actions/${actionId}/approve`);
  return data;
}

export async function rejectAction(actionId: string): Promise<ActionItem> {
  const { data } = await api.post(`/api/actions/${actionId}/reject`);
  return data;
}

export async function updateAction(actionId: string, updates: Partial<ActionItem>): Promise<ActionItem> {
  const { data } = await api.patch(`/api/actions/${actionId}`, updates);
  return data;
}

export async function generateEmailDraft(meetingId: string): Promise<EmailDraft> {
  const { data } = await api.post(`/api/meetings/${meetingId}/email/draft`);
  return data;
}

export async function getEmailDrafts(meetingId: string): Promise<EmailDraft[]> {
  const { data } = await api.get(`/api/meetings/${meetingId}/email`);
  return data;
}

export async function updateEmailDraft(draftId: string, updates: Partial<EmailDraft>): Promise<EmailDraft> {
  const { data } = await api.patch(`/api/emails/${draftId}`, updates);
  return data;
}

export async function regenerateEmailDraft(draftId: string): Promise<EmailDraft> {
  const { data } = await api.post(`/api/emails/${draftId}/regenerate`);
  return data;
}

export async function approveEmailDraft(draftId: string): Promise<EmailDraft> {
  const { data } = await api.post(`/api/emails/${draftId}/approve`);
  return data;
}

export async function sendEmailDraft(draftId: string): Promise<EmailDraft> {
  const { data } = await api.post(`/api/emails/${draftId}/send`);
  return data;
}

export async function deleteEmailDraft(draftId: string): Promise<void> {
  await api.delete(`/api/emails/${draftId}`);
}

export async function resolveConflict(conflictId: string): Promise<ConflictItem> {
  const { data } = await api.post(`/api/conflicts/${conflictId}/resolve`);
  return data;
}

export async function getIntegrationsStatus(): Promise<IntegrationsStatus> {
  const { data } = await api.get("/api/integrations/status");
  return data;
}
