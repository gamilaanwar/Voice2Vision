import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listMeetings } from "../services/api";
import type { MeetingListItem } from "../types";

export default function Dashboard() {
  const [meetings, setMeetings] = useState<MeetingListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  useEffect(() => {
    listMeetings()
      .then(setMeetings)
      .catch(() => setLoadError("Could not reach the Voice2Vision API. Is the backend running?"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-gray-900 tracking-tight">Dashboard</h1>
        <p className="text-gray-500 mt-1">Turn meeting transcripts into execution plans.</p>
      </div>

      {loadError && <div className="card p-4 bg-red-50 text-red-700 border-red-200">{loadError}</div>}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="card p-5">
          <p className="text-gray-500 text-sm">Total meetings</p>
          <p className="text-3xl font-bold mt-1 text-gray-900">{meetings.length}</p>
        </div>
        <div className="card p-5">
          <p className="text-gray-500 text-sm">Meetings analyzed</p>
          <p className="text-3xl font-bold mt-1 text-gray-900">{meetings.filter((m) => m.status === "ready").length}</p>
        </div>
      </div>

      <div className="card p-5">
        <h2 className="font-semibold mb-4 text-gray-900">Recent meetings</h2>
        {loading ? (
          <p className="text-gray-500 text-sm">Loading...</p>
        ) : meetings.length === 0 ? (
          <p className="text-gray-500 text-sm">
            No meetings yet.{" "}
            <Link to="/" className="text-accent hover:underline">
              Analyze your first meeting
            </Link>
            .
          </p>
        ) : (
          <ul className="divide-y divide-gray-200">
            {meetings.map((m) => (
              <li key={m.id} className="py-3 flex items-center justify-between">
                <div>
                  <Link to={`/meetings/${m.id}`} className="font-medium text-gray-900 hover:text-accent">
                    {m.title || "Untitled meeting"}
                  </Link>
                  <p className="text-xs text-gray-500">{new Date(m.created_at).toLocaleString()}</p>
                </div>
                <span
                  className={`badge ${
                    m.status === "ready"
                      ? "bg-emerald-50 text-emerald-700"
                      : m.status === "error"
                      ? "bg-red-50 text-red-700"
                      : "bg-yellow-50 text-yellow-800"
                  }`}
                >
                  {m.status}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
