import { useState } from "react";
import type { ActionItem } from "../types";
import EvidenceModal from "./EvidenceModal";

const priorityColor: Record<string, string> = {
  High: "bg-red-50 text-red-700",
  Medium: "bg-yellow-50 text-yellow-800",
  Low: "bg-gray-100 text-gray-600",
};

const statusColor: Record<string, string> = {
  "Pending Approval": "bg-yellow-50 text-yellow-800",
  Approved: "bg-emerald-50 text-emerald-700",
  Rejected: "bg-red-50 text-red-700",
};

export default function ActionPlanTable({
  items,
  onApprove,
  onReject,
  onEdit,
}: {
  items: ActionItem[];
  onApprove: (id: string) => void;
  onReject: (id: string) => void;
  onEdit: (id: string, updates: Partial<ActionItem>) => void;
}) {
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<Partial<ActionItem>>({});
  const [evidenceFor, setEvidenceFor] = useState<ActionItem | null>(null);

  function startEdit(item: ActionItem) {
    setEditingId(item.id);
    setDraft({ task: item.task, owner: item.owner || "", deadline: item.deadline || "", priority: item.priority });
  }

  function saveEdit(id: string) {
    onEdit(id, draft);
    setEditingId(null);
  }

  return (
    <div className="space-y-3">
      {items.map((item) => (
        <div key={item.id} className="card p-4">
          {editingId === item.id ? (
            <div className="space-y-2">
              <input
                className="input"
                value={draft.task as string}
                onChange={(e) => setDraft({ ...draft, task: e.target.value })}
              />
              <div className="grid grid-cols-3 gap-2">
                <input
                  className="input"
                  placeholder="Owner"
                  value={(draft.owner as string) || ""}
                  onChange={(e) => setDraft({ ...draft, owner: e.target.value })}
                />
                <input
                  className="input"
                  placeholder="Deadline"
                  value={(draft.deadline as string) || ""}
                  onChange={(e) => setDraft({ ...draft, deadline: e.target.value })}
                />
                <select
                  className="input"
                  value={draft.priority as string}
                  onChange={(e) => setDraft({ ...draft, priority: e.target.value as any })}
                >
                  <option>Low</option>
                  <option>Medium</option>
                  <option>High</option>
                </select>
              </div>
              <div className="flex gap-2">
                <button className="btn-primary" onClick={() => saveEdit(item.id)}>Save</button>
                <button className="btn-ghost" onClick={() => setEditingId(null)}>Cancel</button>
              </div>
            </div>
          ) : (
            <>
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="font-medium text-gray-900">{item.task}</p>
                  {item.description && <p className="text-sm text-gray-500 mt-1">{item.description}</p>}
                  {item.human_edited === "true" && (
                    <p className="text-xs text-accent mt-1">AI Generated → Human Edited{item.status === "Approved" ? " → Approved" : ""}</p>
                  )}
                </div>
                <span className={`badge ${statusColor[item.status]}`}>{item.status}</span>
              </div>

              <div className="flex flex-wrap gap-4 mt-3 text-sm">
                <div>
                  <span className="text-gray-500">Owner: </span>
                  <span className={item.owner_status === "unclear" || item.owner_status === "missing" ? "text-yellow-700" : "text-gray-900"}>
                    {item.owner || "Unclear"}
                  </span>
                  {item.owner_status === "suggested" && <span className="text-xs text-gray-500"> (suggested)</span>}
                </div>
                <div>
                  <span className="text-gray-500">Deadline: </span>
                  <span className={item.deadline_status === "missing" ? "text-yellow-700" : "text-gray-900"}>
                    {item.deadline || "Not specified"}
                  </span>
                </div>
                <div>
                  <span className={`badge ${priorityColor[item.priority]}`}>{item.priority}</span>
                </div>
              </div>

              <div className="flex items-center gap-2 mt-4">
                {item.status === "Pending Approval" && (
                  <>
                    <button className="btn-primary" onClick={() => onApprove(item.id)}>Approve</button>
                    <button className="btn-ghost" onClick={() => startEdit(item)}>Edit</button>
                    <button className="btn-danger" onClick={() => onReject(item.id)}>Reject</button>
                  </>
                )}
                <button className="text-xs text-accent hover:underline ml-auto" onClick={() => setEvidenceFor(item)}>
                  View Evidence
                </button>
              </div>
            </>
          )}
        </div>
      ))}

      {evidenceFor && <EvidenceModal evidence={evidenceFor.evidence} onClose={() => setEvidenceFor(null)} />}
    </div>
  );
}
