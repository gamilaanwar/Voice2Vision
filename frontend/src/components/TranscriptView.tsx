import { useEffect, useRef } from "react";
import type { TranscriptSegment } from "../types";

export default function TranscriptView({
  segments,
  highlightSegmentId,
}: {
  segments: TranscriptSegment[];
  highlightSegmentId?: string | null;
}) {
  const refs = useRef<Record<string, HTMLDivElement | null>>({});

  useEffect(() => {
    if (highlightSegmentId && refs.current[highlightSegmentId]) {
      refs.current[highlightSegmentId]?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, [highlightSegmentId]);

  return (
    <div className="space-y-3">
      {segments.map((seg) => (
        <div
          key={seg.id}
          ref={(el) => (refs.current[seg.id] = el)}
          className={`p-3 rounded-md border transition-colors ${
            seg.id === highlightSegmentId ? "bg-accent/5 border-accent/40" : "bg-white border-gray-200"
          }`}
        >
          <div className="flex items-center gap-2 text-xs text-gray-500 mb-1">
            {seg.start_time != null && <span>{formatTime(seg.start_time)}</span>}
            <span className="font-medium text-gray-800">{seg.speaker || "Unknown"}</span>
          </div>
          <p className="text-sm text-gray-700">{seg.text}</p>
        </div>
      ))}
      {segments.length === 0 && <p className="text-sm text-gray-500">No transcript segments found.</p>}
    </div>
  );
}

function formatTime(seconds: number) {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}
