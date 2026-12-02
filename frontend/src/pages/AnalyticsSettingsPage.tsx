import React, { useEffect, useState } from "react";
import { Activity, CheckCircle2, Save } from "lucide-react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

const ROLES = [
  "Software Developer",
  "Full-Stack Engineer",
  "Backend Engineer",
  "Frontend Engineer",
  "AI / ML Engineer",
];

export const AnalyticsPage: React.FC = () => {
  const [timeline, setTimeline] = useState<any[]>([]);

  useEffect(() => {
    api.get("/analytics/progress").then((res) => {
      const formatted = res.data.map((d: any, idx: number) => ({
        ...d,
        label: `Snap ${idx + 1}`,
      }));
      setTimeline(formatted);
    });
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Career Progress Analytics</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Historical snapshots of your Career Readiness Index, verified skills, and roadmap completion.
        </p>
      </div>

      <div className="glass-card p-6">
        <div className="flex items-center gap-2 mb-4">
          <Activity className="w-5 h-5 text-indigo-400" />
          <h2 className="font-semibold text-base">Readiness Score Trajectory</h2>
        </div>
        {timeline.length > 0 ? (
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={timeline}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis dataKey="label" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0f172a",
                    borderColor: "#334155",
                    borderRadius: "12px",
                    color: "#f8fafc",
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="readiness_score"
                  name="Readiness (%)"
                  stroke="#6366f1"
                  strokeWidth={2.5}
                  dot={{ r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="roadmap_completion"
                  name="Roadmap (%)"
                  stroke="#10b981"
                  strokeWidth={2}
                  dot={{ r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="text-sm text-slate-400 py-12 text-center">
            No historical snapshots yet. Upload a resume, add skills, or pass an assessment to start tracking growth!
          </p>
        )}
      </div>
    </div>
  );
};

export const SettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [targetRole, setTargetRole] = useState(user?.target_role || "Software Developer");
  const [weeklyHours, setWeeklyHours] = useState(user?.weekly_hours || 12);
  const [githubUrl, setGithubUrl] = useState(user?.github_url || "");
  const [portfolioUrl, setPortfolioUrl] = useState(user?.portfolio_url || "");
  const [bio, setBio] = useState(user?.bio || "");
  const [saved, setSaved] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(false);
    await api.patch("/users/me", {
      full_name: fullName,
      target_role: targetRole,
      weekly_hours: weeklyHours,
      github_url: githubUrl,
      portfolio_url: portfolioUrl,
      bio,
    });
    await refreshUser();
    setSaved(true);
  };

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Profile &amp; Career Settings</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Configure your target role, weekly study capacity, and portfolio links.
        </p>
      </div>

      {saved && (
        <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-sm flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4" />
          Profile updated successfully.
        </div>
      )}

      <form onSubmit={handleSave} className="glass-card p-6 space-y-4">
        <div>
          <label className="block text-xs font-medium mb-1">Full Name</label>
          <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="input-field" />
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1">Target Role</label>
            <select value={targetRole} onChange={(e) => setTargetRole(e.target.value)} className="input-field">
              {ROLES.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Weekly Study Hours</label>
            <input
              type="number"
              min={1}
              max={80}
              value={weeklyHours}
              onChange={(e) => setWeeklyHours(Number(e.target.value))}
              className="input-field"
            />
          </div>
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1">GitHub URL</label>
            <input value={githubUrl} onChange={(e) => setGithubUrl(e.target.value)} className="input-field" />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Portfolio URL</label>
            <input value={portfolioUrl} onChange={(e) => setPortfolioUrl(e.target.value)} className="input-field" />
          </div>
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Bio</label>
          <textarea rows={3} value={bio} onChange={(e) => setBio(e.target.value)} className="input-field resize-none" />
        </div>
        <button type="submit" className="btn-primary">
          <Save className="w-4 h-4" />
          Save Changes
        </button>
      </form>
    </div>
  );
};
