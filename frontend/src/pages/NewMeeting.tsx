import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { submitTranscriptFile, submitTranscriptText } from "../services/api";

const TEXTAREA_MAX_HEIGHT_PX = 320;

const STAGES = [
  "Reading transcript...",
  "Understanding meeting...",
  "Extracting decisions...",
  "Finding action items...",
  "Detecting dependencies...",
  "Detecting conflicts...",
  "Creating action plan...",
];

const SAMPLE = `Sarah: We need to prepare the client presentation for next week's meeting.

John: I can prepare the first draft.

Sarah: Great. Please send it to me by Thursday.

John: Sure.

Maya: Before we send it to the client, I need to review the pricing slides.

Sarah: Okay, Maya will review the pricing slides before the presentation is finalized.

John: Are we launching the campaign on Friday?

Sarah: I think Monday would be better.

John: I thought we agreed on Friday.

Sarah: We need to confirm that before the campaign goes live.`;

const FEATURES = [
  {
    icon: (
      <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" strokeLinecap="round" strokeLinejoin="round" />
    ),
    label: "Decisions & action items",
  },
  {
    icon: (
      <path
        d="M13 10V3L4 14h7v7l9-11h-7z"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    ),
    label: "Conflicts flagged automatically",
  },
  {
    icon: (
      <path
        d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    ),
    label: "Every claim traced to evidence",
  },
];

function UploadIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="w-4 h-4">
      <path d="M12 16V4M12 4l-4 4M12 4l4 4" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

function SendIcon() {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.25" className="w-4 h-4">
      <path d="M12 19V5M12 5l-6 6M12 5l6 6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function NewMeeting() {
  const [transcript, setTranscript] = useState("");
  const [stageIndex, setStageIndex] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const navigate = useNavigate();

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, TEXTAREA_MAX_HEIGHT_PX)}px`;
  }, [transcript]);

  function runStages() {
    setStageIndex(0);
    return setInterval(() => {
      setStageIndex((i) => (i < STAGES.length - 1 ? i + 1 : i));
    }, 700);
  }

  async function handleSubmitText() {
    if (!transcript.trim() || submitting) return;
    setError(null);
    setSubmitting(true);
    const interval = runStages();
    try {
      const meeting = await submitTranscriptText(transcript);
      clearInterval(interval);
      navigate(`/meetings/${meeting.id}`);
    } catch (e: any) {
      clearInterval(interval);
      setSubmitting(false);
      setError(e?.response?.data?.detail || "Something went wrong analyzing this transcript.");
    }
  }

  async function handleFileSelected(file: File) {
    setError(null);
    setSubmitting(true);
    const interval = runStages();
    try {
      const meeting = await submitTranscriptFile(file);
      clearInterval(interval);
      navigate(`/meetings/${meeting.id}`);
    } catch (e: any) {
      clearInterval(interval);
      setSubmitting(false);
      setError(e?.response?.data?.detail || "Something went wrong analyzing this transcript.");
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmitText();
    }
  }

  if (submitting) {
    return (
      <div className="max-w-xl mx-auto card p-8 text-center space-y-4 mt-24">
        <div className="animate-pulse text-accent font-medium text-sm">{STAGES[stageIndex]}</div>
        <div className="w-full bg-gray-100 rounded-full h-1.5">
          <div
            className="bg-accent h-1.5 rounded-full transition-all"
            style={{ width: `${((stageIndex + 1) / STAGES.length) * 100}%` }}
          />
        </div>
        <p className="text-xs text-gray-500">Ready for review shortly...</p>
      </div>
    );
  }

  return (
    <div className="relative min-h-[70vh] flex flex-col items-center justify-center gap-10 text-center overflow-hidden">
      <div className="pointer-events-none absolute -top-24 left-1/2 -translate-x-1/2 w-[560px] h-[560px] rounded-full bg-accent/[0.06] blur-3xl" />
      <div className="pointer-events-none absolute top-40 left-1/2 -translate-x-[calc(50%+220px)] w-64 h-64 rounded-full bg-accent/[0.05] blur-3xl" />
      <div className="pointer-events-none absolute top-40 left-1/2 translate-x-[calc(-50%+220px)] w-64 h-64 rounded-full bg-accent/[0.05] blur-3xl" />

      <div className="relative">
        <span className="inline-block text-xs font-semibold tracking-wide text-accent bg-accent/[0.08] rounded-full px-3 py-1 mb-4">
          AI MEETING INTELLIGENCE
        </span>
        <h1 className="text-4xl font-bold text-accent tracking-tight">Voice2Vision</h1>
        <p className="text-gray-500 mt-3 max-w-md mx-auto">
          Paste a transcript or upload a file to generate a human-approved action plan.
        </p>
      </div>

      <div className="relative w-full max-w-2xl space-y-4">
        <div className="card flex items-end gap-2 p-3 rounded-xl transition-shadow focus-within:ring-2 focus-within:ring-accent/30 focus-within:border-accent/40">
          <textarea
            ref={textareaRef}
            className="flex-1 bg-transparent resize-none outline-none text-sm placeholder:text-gray-500 overflow-y-auto py-2 px-2"
            style={{ maxHeight: TEXTAREA_MAX_HEIGHT_PX }}
            rows={2}
            placeholder="Paste transcript"
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            onKeyDown={handleKeyDown}
          />
          <button
            className="btn-primary !p-2.5 rounded-md disabled:opacity-40 disabled:cursor-not-allowed shrink-0 transition-transform hover:scale-105 active:scale-95"
            disabled={!transcript.trim()}
            onClick={handleSubmitText}
            aria-label="Analyze transcript"
          >
            <SendIcon />
          </button>
        </div>

        <div className="flex items-center justify-center gap-4">
          <button
            className="btn-ghost flex items-center gap-2 text-sm"
            onClick={() => fileInputRef.current?.click()}
          >
            <UploadIcon />
            Upload transcript
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".txt,.docx,.pdf,.json"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) handleFileSelected(file);
              e.target.value = "";
            }}
          />
          <button className="text-sm text-gray-500 hover:text-gray-700" onClick={() => setTranscript(SAMPLE)}>
            Use sample transcript
          </button>
        </div>

        {error && <p className="text-sm text-red-600">{error}</p>}
      </div>

      <div className="relative flex flex-wrap items-center justify-center gap-x-8 gap-y-3">
        {FEATURES.map((f) => (
          <div key={f.label} className="flex items-center gap-2 text-sm text-gray-500">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="w-4 h-4 text-accent shrink-0">
              {f.icon}
            </svg>
            {f.label}
          </div>
        ))}
      </div>
    </div>
  );
}
