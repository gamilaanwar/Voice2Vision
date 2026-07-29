import { useState } from "react";
import type { Decision } from "../types";
import EvidenceModal from "./EvidenceModal";

export default function DecisionCard({ decision }: { decision: Decision }) {
  const [showEvidence, setShowEvidence] = useState(false);
  return (
    <div className="card p-4">
      <p className="font-medium text-gray-900">{decision.decision}</p>
      <div className="flex items-center justify-between mt-2 text-sm text-gray-500">
        <span>{decision.stated_by || "Unknown participant"}</span>
        <span>Confidence: {Math.round(decision.confidence * 100)}%</span>
      </div>
      <button className="text-xs text-accent hover:underline mt-2" onClick={() => setShowEvidence(true)}>
        View Evidence
      </button>
      {showEvidence && <EvidenceModal evidence={decision.evidence} onClose={() => setShowEvidence(false)} />}
    </div>
  );
}
