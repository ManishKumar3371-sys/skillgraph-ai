import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Info, Search, Target } from "lucide-react";
import api from "../api/client";

const BADGE: Record<string, string> = {
  Strong: "bg-emerald-500/15 text-emerald-400",
  "Needs Improvement": "bg-amber-500/15 text-amber-400",
  "Not Verified": "bg-indigo-500/15 text-indigo-400",
  Missing: "bg-rose-500/15 text-rose-400",
};

export const SkillGapPage: React.FC = () => {
  const [roles, setRoles] = useState<any[]>([]);
  const [selectedRoleId, setSelectedRoleId] = useState<number | "">("");
  const [customJD, setCustomJD] = useState("");
  const [analysis, setAnalysis] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get("/jobs/roles").then((res) => {
      setRoles(res.data);
      if (res.data.length > 0) setSelectedRoleId(res.data[0].id);
    });
    api.post("/analysis/skill-gap", {}).then((res) => setAnalysis(res.data));
  }, []);

  const runAnalysis = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload =
        customJD.trim().length >= 20
          ? { job_description: customJD, job_title: "Custom Job Description" }
          : { job_role_id: selectedRoleId || undefined };
      const res = await api.post("/analysis/skill-gap", payload);
      setAnalysis(res.data);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Intelligent Skill Gap &amp; JD Analyzer</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Compare your verified &amp; self-reported skills against a target role or paste any job description.
        </p>
      </div>

      <form onSubmit={runAnalysis} className="glass-card p-6 space-y-4">
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1.5">Select Target Career Role</label>
            <select
              value={selectedRoleId}
              onChange={(e) => setSelectedRoleId(Number(e.target.value))}
              className="input-field"
            >
              {roles.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.title} ({r.avg_salary_range})
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-end">
            <button type="submit" disabled={loading} className="btn-primary w-full md:w-auto">
              <Search className="w-4 h-4" />
              {loading ? "Analyzing..." : "Run Skill Gap Analysis"}
            </button>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium mb-1.5">
            Or Paste a Custom Job Description (optional — overrides role selector when ≥ 20 chars)
          </label>
          <textarea
            rows={3}
            value={customJD}
            onChange={(e) => setCustomJD(e.target.value)}
            placeholder="Paste job requirements here (e.g., Must have Python, FastAPI, REST APIs, PostgreSQL, Docker; Nice to have React)..."
            className="input-field resize-none"
          />
        </div>
      </form>

      {analysis && (
        <>
          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <div className="glass-card p-5 lg:col-span-2">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-500">Readiness Index for {analysis.target_role}</span>
                <Target className="w-4 h-4 text-indigo-400" />
              </div>
              <p className="mt-2 text-4xl font-extrabold text-indigo-400">{analysis.readiness_score}%</p>
              <p className="mt-2 text-xs text-slate-400 flex items-start gap-1.5">
                <Info className="w-3.5 h-3.5 shrink-0 mt-0.5 text-slate-500" />
                <span>{analysis.formula_breakdown?.disclaimer}</span>
              </p>
            </div>
            <div className="glass-card p-5">
              <span className="text-xs text-slate-500">Strong (Verified)</span>
              <p className="mt-2 text-2xl font-bold text-emerald-400">{analysis.counts?.strong ?? 0}</p>
            </div>
            <div className="glass-card p-5">
              <span className="text-xs text-slate-500">Needs Improvement / Unverified</span>
              <p className="mt-2 text-2xl font-bold text-amber-400">
                {(analysis.counts?.needs_improvement ?? 0) + (analysis.counts?.not_verified ?? 0)}
              </p>
            </div>
            <div className="glass-card p-5">
              <span className="text-xs text-slate-500">Missing Skills</span>
              <p className="mt-2 text-2xl font-bold text-rose-400">{analysis.counts?.missing ?? 0}</p>
            </div>
          </div>

          <div className="glass-card overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
              <h2 className="font-semibold text-base">Detailed Skill Gap Matrix</h2>
              <code className="text-[11px] text-slate-400 hidden md:block">
                {analysis.formula_breakdown?.formula}
              </code>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="bg-slate-50 dark:bg-slate-900/60 text-xs uppercase text-slate-500">
                  <tr>
                    <th className="px-6 py-3">Skill</th>
                    <th className="px-6 py-3">Importance</th>
                    <th className="px-6 py-3">Current / Target</th>
                    <th className="px-6 py-3">Status</th>
                    <th className="px-6 py-3">Reason &amp; Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                  {(analysis.skills || []).map((s: any) => (
                    <tr key={s.skill_id} className="hover:bg-slate-50/50 dark:hover:bg-slate-900/40">
                      <td className="px-6 py-3.5 font-medium">{s.skill_name}</td>
                      <td className="px-6 py-3.5 capitalize text-slate-400">{s.importance}</td>
                      <td className="px-6 py-3.5">
                        <span className="font-mono">{s.current_level}%</span>
                        <span className="text-slate-500"> / {s.required_level}%</span>
                      </td>
                      <td className="px-6 py-3.5">
                        <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${BADGE[s.classification] || ""}`}>
                          {s.classification}
                        </span>
                      </td>
                      <td className="px-6 py-3.5 text-xs text-slate-400">
                        <div className="flex items-center justify-between gap-2">
                          <span>{s.reason}</span>
                          <Link
                            to={`/assessments?skill=${encodeURIComponent(s.skill_name)}`}
                            className="text-indigo-400 hover:underline font-medium shrink-0"
                          >
                            Verify →
                          </Link>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
