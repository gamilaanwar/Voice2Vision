import type { EmailDraft } from "../types";

export default function EmailEditor({
  draft,
  onChange,
  onRegenerate,
  onApprove,
  onSend,
  onDelete,
  regenerating,
}: {
  draft: EmailDraft;
  onChange: (updates: Partial<EmailDraft>) => void;
  onRegenerate: () => void;
  onApprove: () => void;
  onSend: () => void;
  onDelete?: () => void;
  regenerating: boolean;
}) {
  const isApproved = draft.status === "Approved" || draft.status === "Sent";
  const isSent = draft.status === "Sent";

  return (
    <div className="card p-5 space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-gray-900">Follow-up Email</h3>
        <span
          className={`badge ${
            isSent
              ? "bg-emerald-50 text-emerald-700"
              : isApproved
              ? "bg-blue-50 text-blue-700"
              : "bg-yellow-50 text-yellow-800"
          }`}
        >
          {draft.status}
          {isSent && draft.simulated === "true" ? " (simulated)" : ""}
        </span>
      </div>

      <input
        className="input"
        placeholder="To (comma-separated emails)"
        value={draft.to || ""}
        disabled={isSent}
        onChange={(e) => onChange({ to: e.target.value })}
      />
      <input
        className="input"
        placeholder="CC (optional)"
        value={draft.cc || ""}
        disabled={isSent}
        onChange={(e) => onChange({ cc: e.target.value })}
      />
      <input
        className="input"
        placeholder="Subject"
        value={draft.subject || ""}
        disabled={isSent}
        onChange={(e) => onChange({ subject: e.target.value })}
      />
      <textarea
        className="input h-64"
        value={draft.body || ""}
        disabled={isSent}
        onChange={(e) => onChange({ body: e.target.value })}
      />

      <div className="flex gap-2">
        {!isSent && (
          <button className="btn-ghost" onClick={onRegenerate} disabled={regenerating}>
            {regenerating ? "Regenerating..." : "Regenerate"}
          </button>
        )}
        {!isApproved && (
          <button className="btn-primary" onClick={onApprove}>
            Approve
          </button>
        )}
        {isApproved && !isSent && (
          <button className="btn-primary" onClick={onSend}>
            Send
          </button>
        )}
        {!isSent && onDelete && (
          <button className="btn-danger ml-auto" onClick={onDelete}>
            Discard
          </button>
        )}
      </div>
      {!isApproved && (
        <p className="text-xs text-gray-500">The Send button is enabled only after you approve this draft.</p>
      )}
    </div>
  );
}
