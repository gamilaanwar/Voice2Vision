import type { Evidence } from "../types";

export default function EvidenceModal({
  evidence,
  onClose,
}: {
  evidence: Evidence[];
  onClose: () => void;
}) {
  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 px-4" onClick={onClose}>
      <div className="card max-w-lg w-full p-5" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold text-gray-900">Transcript evidence</h3>
          <button className="text-gray-400 hover:text-gray-900" onClick={onClose}>
            ✕
          </button>
        </div>
        {evidence.length === 0 ? (
          <p className="text-sm text-gray-500">No linked transcript evidence was recorded for this item.</p>
        ) : (
          <ul className="space-y-3">
            {evidence.map((e, i) => (
              <li key={i} className="bg-gray-50 border border-gray-200 rounded-md p-3 border-l-2 border-l-accent">
                <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                  <span className="font-medium text-gray-800">{e.speaker || "Unknown speaker"}</span>
                  {e.start_time != null && <span>{e.start_time.toFixed(1)}s</span>}
                </div>
                <p className="text-sm text-gray-700">{e.text}</p>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
