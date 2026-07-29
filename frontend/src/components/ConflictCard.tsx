import type { ConflictItem } from "../types";

export default function ConflictCard({
  conflict,
  onResolve,
}: {
  conflict: ConflictItem;
  onResolve?: (conflictId: string) => void;
}) {
  const resolved = conflict.status === "Resolved";

  return (
    <div className={`card p-4 ${resolved ? "border-emerald-200" : "border-red-200"}`}>
      <p className="text-xs uppercase tracking-wide text-red-600 font-semibold mb-2">Conflict</p>
      <p className="text-sm text-gray-700 mb-3">{conflict.description}</p>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div className="bg-gray-50 border border-gray-200 rounded-md p-3">
          <p className="text-xs text-gray-500">{conflict.statement_1_speaker || "Speaker 1"}</p>
          <p className="text-sm mt-1 text-gray-800">"{conflict.statement_1}"</p>
        </div>
        <div className="bg-gray-50 border border-gray-200 rounded-md p-3">
          <p className="text-xs text-gray-500">{conflict.statement_2_speaker || "Speaker 2"}</p>
          <p className="text-sm mt-1 text-gray-800">"{conflict.statement_2}"</p>
        </div>
      </div>
      <div className="flex items-center justify-between mt-3">
        <span className={`badge ${resolved ? "bg-emerald-50 text-emerald-700" : "bg-red-50 text-red-700"}`}>
          {conflict.status}
        </span>
        {!resolved && onResolve && (
          <button className="btn-primary text-sm" onClick={() => onResolve(conflict.id)}>
            Mark as Resolved
          </button>
        )}
      </div>
    </div>
  );
}
