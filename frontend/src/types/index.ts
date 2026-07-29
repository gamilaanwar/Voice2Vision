export type OwnerStatus = "explicit" | "suggested" | "unclear" | "missing";
export type DeadlineStatus = "explicit" | "suggested" | "unclear" | "missing";
export type ActionStatus = "Pending Approval" | "Approved" | "Rejected";

export interface Evidence {
  segment_id?: string;
  speaker?: string;
  text?: string;
  start_time?: number;
  end_time?: number;
}

export interface Meeting {
  id: string;
  title: string | null;
  status: "processing" | "ready" | "error";
  error_message?: string | null;
  summary?: string | null;
  main_topics: string[];
  participants: { id: string; name: string; email?: string; speaker_label?: string }[];
  created_at: string;
  updated_at: string;
}

export interface MeetingListItem {
  id: string;
  title: string | null;
  status: string;
  created_at: string;
}

export interface Decision {
  id: string;
  decision: string;
  stated_by: string | null;
  confidence: number;
  evidence: Evidence[];
}

export interface ActionItem {
  id: string;
  task: string;
  description: string | null;
  owner: string | null;
  owner_status: OwnerStatus;
  deadline: string | null;
  deadline_status: DeadlineStatus;
  priority: "Low" | "Medium" | "High";
  status: ActionStatus;
  confidence: number;
  human_edited: "true" | "false";
  notes: string | null;
  missing_information: string[];
  conflicts: string[];
  evidence: Evidence[];
}

export interface Dependency {
  id: string;
  action_item_id: string;
  depends_on_action_item_id: string | null;
  description: string;
}

export interface ConflictItem {
  id: string;
  description: string;
  statement_1: string | null;
  statement_1_speaker: string | null;
  statement_2: string | null;
  statement_2_speaker: string | null;
  status: string;
}

export interface MissingInfoItem {
  id: string;
  category: string | null;
  description: string;
  status: string;
}

export interface Analysis {
  decisions: Decision[];
  action_items: ActionItem[];
  dependencies: Dependency[];
  conflicts: ConflictItem[];
  missing_information: MissingInfoItem[];
}

export interface TranscriptSegment {
  id: string;
  speaker: string | null;
  text: string;
  start_time: number | null;
  end_time: number | null;
  sequence_number: number;
}

export interface EmailDraft {
  id: string;
  to: string | null;
  cc: string | null;
  subject: string | null;
  body: string | null;
  status: "Draft" | "Approved" | "Sent";
  sent_at: string | null;
  simulated: "true" | "false";
}

export interface IntegrationsStatus {
  demo_mode: boolean;
  gmail: { status: string; account_label: string | null };
}
