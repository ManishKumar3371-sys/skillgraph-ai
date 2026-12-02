import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  ArrowRight,
  Award,
  CheckCircle2,
  FileText,
  Gauge,
  Layers,
  Map,
  Target,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import api from "../api/client";

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/analytics/dashboard")
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-10 w-64 bg-slate-800/60 rounded-xl" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-32 bg-slate-800/50 rounded-2xl" />
          ))}
        </div>
        <div className="h-72 bg-slate-800/50 rounded-2xl" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Career Intelligence Overview</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Live readiness &amp; evidence tracking for{" "}
            <span className="font-semibold text-indigo-500">{data?.target_role}</span>
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link to="/resume" className="btn-secondary">
            <FileText className="w-4 h-4" />
            Upload Resume
          </Link>
          <Link to="/skill-gap" className="btn-primary">
            <Target className="w-4 h-4" />
            Run Gap Analysis
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
              Career Readiness Index
            </span>
            <Gauge className="w-4 h-4 text-indigo-400" />
          </div>
          <p className="mt-2 text-3xl font-bold">{data?.readiness_score ?? 0}%</p>
          <p className="mt-1 text-xs text-slate-500">Weighted by skill evidence</p>
        </div>

        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
              Verified / Total Skills
            </span>
            <Award className="w-4 h-4 text-emerald-400" />
          </div>
          <p className="mt-2 text-3xl font-bold">
            {data?.verified_skills ?? 0}
            <span className="text-base font-normal text-slate-400"> / {data?.total_skills ?? 0}</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">Assessment-verified skills</p>
        </div>

        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
              Missing Role Skills
            </span>
            <AlertTriangle className="w-4 h-4 text-amber-400" />
          </div>
          <p className="mt-2 text-3xl font-bold">{data?.missing_skills_count ?? 0}</p>
          <p className="mt-1 text-xs text-slate-500">
            +{data?.needs_improvement_count ?? 0} need improvement
          </p>
        </div>

        <div className="glass-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
              Active Roadmap Progress
            </span>
            <Map className="w-4 h-4 text-purple-400" />
          </div>
          <p className="mt-2 text-3xl font-bold">{data?.roadmap_progress ?? 0}%</p>
          <p className="mt-1 text-xs text-slate-500 truncate">
            {data?.active_roadmap_title || "No active roadmap yet"}
          </p>
        </div>
      </div>

      {/* Main Grid */}
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-base flex items-center gap-2">
              <Layers className="w-4 h-4 text-indigo-400" />
              Category-wise Readiness Breakdown
            </h2>
            <Link to="/skill-gap" className="text-xs text-indigo-400 hover:underline">
              Full Report →
            </Link>
          </div>
          {data?.categories?.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.categories}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                  <XAxis dataKey="category" stroke="#94a3b8" fontSize={12} />
                  <YAxis stroke="#94a3b8" fontSize={12} domain={[0, 100]} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#0f172a",
                      borderColor: "#334155",
                      borderRadius: "12px",
                      color: "#f8fafc",
                    }}
                  />
                  <Bar dataKey="readiness_percent" fill="#6366f1" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-sm text-slate-400">
              Upload your resume or add skills to view category readiness.
            </div>
          )}
        </div>

        <div className="glass-card p-6 flex flex-col">
          <h2 className="font-semibold text-base mb-4">Top Priority Skill Gaps</h2>
          <div className="space-y-3 flex-1">
            {(data?.top_gaps || []).map((g: any) => (
              <div
                key={g.skill_id}
                className="p-3 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium truncate">{g.skill_name}</p>
                  <p className="text-xs text-slate-500">
                    {g.current_level}% / {g.required_level}% • {g.classification}
                  </p>
                </div>
                <Link
                  to={`/assessments?skill=${encodeURIComponent(g.skill_name)}`}
                  className="text-xs font-medium px-2.5 py-1 rounded-lg bg-indigo-500/15 text-indigo-400 hover:bg-indigo-500/25 shrink-0"
                >
                  Verify
                </Link>
              </div>
            ))}
          </div>
          <Link to="/roadmap" className="btn-primary mt-4 w-full">
            Open Learning Roadmap
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>

      {/* Recent Assessments */}
      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-base">Recent Skill Verifications</h2>
          <Link to="/assessments" className="text-xs text-indigo-400 hover:underline">
            Take Assessment →
          </Link>
        </div>
        {data?.recent_assessments?.length > 0 ? (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {data.recent_assessments.map((a: any) => (
              <div
                key={a.id}
                className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 flex items-center justify-between"
              >
                <div>
                  <p className="text-sm font-medium">{a.skill_name}</p>
                  <p className="text-xs text-slate-500">Score: {a.score_percent}%</p>
                </div>
                <span
                  className={`inline-flex items-center gap-1 text-xs font-semibold px-2.5 py-1 rounded-full ${
                    a.passed
                      ? "bg-emerald-500/15 text-emerald-400"
                      : "bg-amber-500/15 text-amber-400"
                  }`}
                >
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  {a.passed ? "Verified" : "Retry"}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-sm text-slate-400">
            No assessments completed yet. Take a skill assessment to upgrade self-reported skills to verified!
          </p>
        )}
      </div>
    </div>
  );
};
