import { Routes, Route, Link, useLocation } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import NewMeeting from "./pages/NewMeeting";
import MeetingPage from "./pages/MeetingPage";
import Integrations from "./pages/Integrations";

function NavBar() {
  const location = useLocation();
  const linkClass = (path: string) =>
    `px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
      location.pathname === path ? "bg-white/10 text-white" : "text-gray-400 hover:text-gray-200"
    }`;

  return (
    <header className="border-b border-black bg-black sticky top-0 z-20">
      <div className="max-w-6xl mx-auto px-6 py-3.5 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2">
          <span className="px-1.5 h-6 rounded bg-accent flex items-center justify-center text-white text-xs font-bold">
            V2V
          </span>
          <span className="text-[15px] font-semibold text-white tracking-tight">Voice2Vision</span>
        </Link>
        <nav className="flex gap-1">
          <Link to="/" className={linkClass("/")}>Home</Link>
          <Link to="/dashboard" className={linkClass("/dashboard")}>Dashboard</Link>
          <Link to="/integrations" className={linkClass("/integrations")}>Integrations</Link>
        </nav>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <div className="min-h-screen">
      <NavBar />
      <main className="max-w-6xl mx-auto px-6 py-8">
        <Routes>
          <Route path="/" element={<NewMeeting />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/meetings/:id" element={<MeetingPage />} />
          <Route path="/integrations" element={<Integrations />} />
        </Routes>
      </main>
    </div>
  );
}
