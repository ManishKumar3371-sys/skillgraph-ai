import React, { useEffect, useState } from "react";
import { FolderGit2, Layers, Sparkles } from "lucide-react";
import api from "../api/client";

export const ProjectsPortfolioPage: React.FC = () => {
  const [projects, setProjects] = useState<any[]>([]);
  const [githubUrl, setGithubUrl] = useState("");
  const [portfolioUrl, setPortfolioUrl] = useState("");
  const [notes, setNotes] = useState("");
  const [report, setReport] = useState<any>(null);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    api.get("/projects/recommendations").then((res) => setProjects(res.data));
  }, []);

  const analyzePortfolio = async (e: React.FormEvent) => {
    e.preventDefault();
    setAnalyzing(true);
    try {
      const res = await api.post("/portfolio/analyze", {
        github_url: githubUrl,
        portfolio_url: portfolioUrl,
        project_notes: notes,
      });
      setReport(res.data);
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Project Recommendations &amp; Portfolio Analyzer</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Build projects specifically chosen to close your skill gaps, and evaluate your portfolio evidence.
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-5">
        {projects.map((p) => (
          <div key={p.title} className="glass-card p-6 space-y-3 flex flex-col justify-between">
            <div className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-400">
                  {p.difficulty}
                </span>
                <span className="text-xs text-emerald-400 font-medium">
                  Closes {p.closes_gaps?.length || 0} gaps
                </span>
              </div>
              <h2 className="font-bold text-base">{p.title}</h2>
              <p className="text-xs text-slate-400">{p.problem_statement}</p>
              <p className="text-xs text-slate-500">
                <span className="font-semibold text-slate-300">Architecture:</span> {p.architecture}
              </p>
            </div>
            <div className="flex flex-wrap gap-1.5 pt-2">
              {p.required_skills.map((s: string) => (
                <span
                  key={s}
                  className={`px-2 py-0.5 rounded text-[11px] font-medium ${
                    p.closes_gaps?.includes(s)
                      ? "bg-amber-500/15 text-amber-400 border border-amber-500/30"
                      : "bg-slate-800 text-slate-300"
                  }`}
                >
                  {s}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>

      <form onSubmit={analyzePortfolio} className="glass-card p-6 space-y-4">
        <div className="flex items-center gap-2">
          <FolderGit2 className="w-5 h-5 text-indigo-400" />
          <h2 className="font-bold text-base">Portfolio &amp; GitHub Evidence Analyzer</h2>
        </div>

        <div className="grid md:grid-cols-2 gap-4">
          <input
            type="url"
            value={githubUrl}
            onChange={(e) => setGithubUrl(e.target.value)}
            placeholder="https://github.com/username"
            className="input-field"
          />
          <input
            type="url"
            value={portfolioUrl}
            onChange={(e) => setPortfolioUrl(e.target.value)}
            placeholder="https://your-portfolio.dev"
            className="input-field"
          />
        </div>

        <textarea
          rows={3}
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Describe your pinned repositories, tech stack, and testing setup (e.g., Built FastAPI REST API with PostgreSQL, Docker, and Pytest)..."
          className="input-field resize-none"
        />

        <button type="submit" disabled={analyzing} className="btn-primary">
          <Sparkles className="w-4 h-4" />
          {analyzing ? "Analyzing..." : "Analyze Portfolio"}
        </button>

        {report && (
          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-3 text-sm">
            <div className="flex items-center gap-2 font-semibold">
              <Layers className="w-4 h-4 text-indigo-400" />
              <span>Detected Stack ({report.detected_skills?.length || 0} skills)</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {(report.detected_skills || []).map((s: any) => (
                <span key={s.skill_id} className="px-2.5 py-0.5 rounded-full bg-indigo-500/15 text-indigo-400 text-xs">
                  {s.skill_name}
                </span>
              ))}
            </div>
            <ul className="text-xs text-slate-400 space-y-1">
              {(report.recommendations || []).map((r: string, i: number) => (
                <li key={i}>• {r}</li>
              ))}
            </ul>
          </div>
        )}
      </form>
    </div>
  );
};
