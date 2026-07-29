import { useEffect, useState } from "react";
import { getIntegrationsStatus } from "../services/api";
import type { IntegrationsStatus } from "../types";

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    connected: "bg-emerald-50 text-emerald-700",
    not_connected: "bg-gray-100 text-gray-600",
    error: "bg-red-50 text-red-700",
  };
  const label: Record<string, string> = {
    connected: "Connected",
    not_connected: "Not Connected",
    error: "Error",
  };
  return <span className={`badge ${styles[status] || styles.not_connected}`}>{label[status] || status}</span>;
}

export default function Integrations() {
  const [status, setStatus] = useState<IntegrationsStatus | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getIntegrationsStatus()
      .then(setStatus)
      .catch(() => setStatus(null))
      .finally(() => setLoading(false));
  }, []);

  const gmailConnected = status?.gmail.status === "connected";

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Integrations</h1>

      {status?.demo_mode && (
        <div className="card p-4 bg-yellow-50 border-yellow-200 text-yellow-800 text-sm">
          DEMO_MODE is enabled on the server. Email sending is simulated and clearly labeled —
          no real external calls are made.
        </div>
      )}

      {loading ? (
        <p className="text-gray-500 text-sm">Loading...</p>
      ) : (
        <div className="card p-5 space-y-3">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-semibold text-gray-900">Gmail</h2>
              <p className="text-sm text-gray-500 mt-1">Used to send approved follow-up emails.</p>
            </div>
            <StatusBadge status={status?.gmail.status || "not_connected"} />
          </div>
          {gmailConnected ? (
            <p className="text-sm text-gray-500">Sending as {status?.gmail.account_label}.</p>
          ) : (
            <p className="text-sm text-gray-500">
              Set <code className="text-gray-700">GMAIL_ADDRESS</code> and{" "}
              <code className="text-gray-700">GMAIL_APP_PASSWORD</code> in <code className="text-gray-700">backend/.env</code>{" "}
              (requires a Gmail App Password — see{" "}
              <a
                className="text-accent hover:underline"
                href="https://myaccount.google.com/apppasswords"
                target="_blank"
                rel="noreferrer"
              >
                myaccount.google.com/apppasswords
              </a>
              ), then restart the backend.
            </p>
          )}
        </div>
      )}
    </div>
  );
}
