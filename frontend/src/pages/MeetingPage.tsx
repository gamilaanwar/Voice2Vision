import { useEffect, useState, useCallback } from "react";
import { useParams } from "react-router-dom";
import {
  getMeeting,
  getAnalysis,
  getTranscript,
  approveAction,
  rejectAction,
  updateAction,
  generateEmailDraft,
  getEmailDrafts,
  updateEmailDraft,
  regenerateEmailDraft,
  approveEmailDraft,
  sendEmailDraft,
  deleteEmailDraft,
  resolveConflict,
} from "../services/api";
import type { Meeting, Analysis, TranscriptSegment, EmailDraft, ActionItem } from "../types";
import ActionPlanTable from "../components/ActionPlanTable";
import DecisionCard from "../components/DecisionCard";
import ConflictCard from "../components/ConflictCard";
import MissingInfoCard from "../components/MissingInfoCard";
import TranscriptView from "../components/TranscriptView";
import EmailEditor from "../components/EmailEditor";

type Tab = "Overview" | "Decisions" | "Action Plan" | "Dependencies" | "Conflicts" | "Missing Information" | "Transcript" | "Follow-up Email";

const TABS: Tab[] = [
  "Overview",
  "Decisions",
  "Action Plan",
  "Dependencies",
  "Conflicts",
  "Missing Information",
  "Transcript",
  "Follow-up Email",
];

export default function MeetingPage() {
  const { id } = useParams<{ id: string }>();
  const [meeting, setMeeting] = useState<Meeting | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [segments, setSegments] = useState<TranscriptSegment[]>([]);
  const [emailDrafts, setEmailDrafts] = useState<EmailDraft[]>([]);
  const [tab, setTab] = useState<Tab>("Overview");
  const [error, setError] = useState<string | null>(null);
  const [generatingEmail, setGeneratingEmail] = useState(false);
  const [regeneratingId, setRegeneratingId] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    if (!id) return;
    try {
      const [m, a, t, drafts] = await Promise.all([
        getMeeting(id),
        getAnalysis(id),
        getTranscript(id),
        getEmailDrafts(id),
      ]);
      setMeeting(m);
      setAnalysis(a);
      setSegments(t);
      setEmailDrafts(drafts);
    } catch (e: any) {
      setError(e?.response?.data?.detail || "Could not load this meeting.");
    }
  }, [id]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  if (error) return <div className="card p-5 bg-red-50 text-red-700 border-red-200">{error}</div>;
  if (!meeting || !analysis) return <p className="text-gray-500">Loading meeting...</p>;

  async function handleApprove(actionId: string) {
    await approveAction(actionId);
    refresh();
  }
  async function handleReject(actionId: string) {
    await rejectAction(actionId);
    refresh();
  }
  async function handleResolveConflict(conflictId: string) {
    await resolveConflict(conflictId);
    refresh();
  }
  async function handleEdit(actionId: string, updates: Partial<ActionItem>) {
    await updateAction(actionId, updates);
    refresh();
  }
  function replaceDraft(updated: EmailDraft) {
    setEmailDrafts((prev) => prev.map((d) => (d.id === updated.id ? updated : d)));
  }

  async function handleGenerateNewDraft() {
    if (!id) return;
    setGeneratingEmail(true);
    try {
      const draft = await generateEmailDraft(id);
      setEmailDrafts((prev) => [draft, ...prev]);
    } catch (e: any) {
      setError(e?.response?.data?.detail || "Could not generate the follow-up email.");
    } finally {
      setGeneratingEmail(false);
    }
  }

  async function handleEmailChange(draftId: string, updates: Partial<EmailDraft>) {
    replaceDraft(await updateEmailDraft(draftId, updates));
  }

  async function handleEmailRegenerate(draftId: string) {
    setRegeneratingId(draftId);
    try {
      replaceDraft(await regenerateEmailDraft(draftId));
    } finally {
      setRegeneratingId(null);
    }
  }

  async function handleEmailApprove(draftId: string) {
    replaceDraft(await approveEmailDraft(draftId));
  }

  async function handleEmailSend(draftId: string) {
    replaceDraft(await sendEmailDraft(draftId));
  }

  async function handleEmailDelete(draftId: string) {
    await deleteEmailDraft(draftId);
    setEmailDrafts((prev) => prev.filter((d) => d.id !== draftId));
  }

  const approvedCount = analysis.action_items.filter((a) => a.status === "Approved").length;

  return (
    <div className="space-y-6">
      <div className="card p-5">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{meeting.title || "Untitled meeting"}</h1>
            <p className="text-sm text-gray-500 mt-1">{new Date(meeting.created_at).toLocaleString()}</p>
          </div>
          <span
            className={`badge ${
              meeting.status === "ready"
                ? "bg-emerald-50 text-emerald-700"
                : meeting.status === "error"
                ? "bg-red-50 text-red-700"
                : "bg-yellow-50 text-yellow-800"
            }`}
          >
            {meeting.status}
          </span>
        </div>
        {meeting.participants.length > 0 && (
          <p className="text-sm text-gray-500 mt-3">
            Participants: {meeting.participants.map((p) => p.name).join(", ")}
          </p>
        )}
      </div>

      {meeting.status === "error" && (
        <div className="card p-4 bg-red-50 border-red-200 text-red-700 text-sm">
          <p className="font-semibold mb-1">This meeting failed to analyze.</p>
          <p>{meeting.error_message || "An unknown error occurred during analysis."}</p>
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        {TABS.map((t) => (
          <button
            key={t}
            className={`btn text-sm ${tab === t ? "btn-primary" : "btn-ghost"}`}
            onClick={() => setTab(t)}
          >
            {t}
          </button>
        ))}
      </div>

      {tab === "Overview" && (
        <div className="card p-5 space-y-3">
          <h2 className="font-semibold text-gray-900">Summary</h2>
          <p className="text-sm text-gray-700">{meeting.summary || "No summary available."}</p>
          <h2 className="font-semibold pt-2 text-gray-900">Main topics</h2>
          <div className="flex flex-wrap gap-2">
            {meeting.main_topics.map((topic, i) => (
              <span key={i} className="badge bg-gray-100 text-gray-700">
                {topic}
              </span>
            ))}
          </div>
        </div>
      )}

      {tab === "Decisions" && (
        <div className="space-y-3">
          {analysis.decisions.length === 0 && <p className="text-gray-500 text-sm">No decisions recorded.</p>}
          {analysis.decisions.map((d) => (
            <DecisionCard key={d.id} decision={d} />
          ))}
        </div>
      )}

      {tab === "Action Plan" && (
        <div className="space-y-3">
          <ActionPlanTable
            items={analysis.action_items}
            onApprove={handleApprove}
            onReject={handleReject}
            onEdit={handleEdit}
          />
        </div>
      )}

      {tab === "Dependencies" && (
        <div className="space-y-3">
          {analysis.dependencies.length === 0 && <p className="text-gray-500 text-sm">No dependencies detected.</p>}
          {analysis.dependencies.map((dep) => (
            <div key={dep.id} className="card p-4 text-sm text-gray-700">
              {dep.description}
            </div>
          ))}
        </div>
      )}

      {tab === "Conflicts" && (
        <div className="space-y-3">
          {analysis.conflicts.length === 0 && <p className="text-gray-500 text-sm">No conflicts detected.</p>}
          {analysis.conflicts.map((c) => (
            <ConflictCard key={c.id} conflict={c} onResolve={handleResolveConflict} />
          ))}
        </div>
      )}

      {tab === "Missing Information" && (
        <div className="space-y-3">
          {analysis.missing_information.length === 0 && (
            <p className="text-gray-500 text-sm">Nothing flagged as missing.</p>
          )}
          {analysis.missing_information.map((m) => (
            <MissingInfoCard key={m.id} item={m} />
          ))}
        </div>
      )}

      {tab === "Transcript" && <TranscriptView segments={segments} />}

      {tab === "Follow-up Email" && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-sm text-gray-500">
              {approvedCount === 0
                ? "Approve at least one action item in the Action Plan tab to generate a follow-up email."
                : emailDrafts.length === 0
                ? "No follow-up emails yet."
                : `${emailDrafts.length} follow-up email${emailDrafts.length === 1 ? "" : "s"}`}
            </p>
            <button
              className="btn-primary"
              disabled={approvedCount === 0 || generatingEmail}
              onClick={handleGenerateNewDraft}
            >
              {generatingEmail ? "Generating..." : "Generate New Draft"}
            </button>
          </div>

          {emailDrafts.map((draft) => (
            <EmailEditor
              key={draft.id}
              draft={draft}
              onChange={(updates) => handleEmailChange(draft.id, updates)}
              onRegenerate={() => handleEmailRegenerate(draft.id)}
              onApprove={() => handleEmailApprove(draft.id)}
              onSend={() => handleEmailSend(draft.id)}
              onDelete={() => handleEmailDelete(draft.id)}
              regenerating={regeneratingId === draft.id}
            />
          ))}
        </div>
      )}
    </div>
  );
}
