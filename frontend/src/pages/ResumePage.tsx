import React, { useEffect, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileText,
  Sparkles,
  Upload,
} from "lucide-react";
import api from "../api/client";

export const ResumePage: React.FC = () => {
  const [resumes, setResumes] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [pasteText, setPasteText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  const loadResumes = async () => {
    const res = await api.get("/resumes");
    setResumes(res.data);
    if (res.data.length > 0 && !selected) {
      setSelected(res.data[0]);
    }
  };

  useEffect(() => {
    loadResumes();
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError("");
    setSuccessMsg("");
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await api.post("/resumes/upload?auto_apply_skills=true", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setSelected(res.data);
      setSuccessMsg(`Parsed ${res.data.filename} and synced ${res.data.skills_added_to_profile} new skills to your profile.`);
      await loadResumes();
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to parse resume file.");
    } finally {
      setLoading(false);
    }
  };

  const handlePasteAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (pasteText.trim().length < 20) {
      setError("Please paste at least 20 characters of resume content.");
      return;
    }
    setError("");
    setSuccessMsg("");
    setLoading(true);
    try {
      const res = await api.post("/resumes/analyze-text", {
        filename: "pasted_resume.txt",
        text: pasteText,
        auto_apply_skills: true,
      });
      setSelected(res.data);
      setSuccessMsg(`Analyzed resume and synced ${res.data.skills_added_to_profile} new skills to your profile.`);
      setPasteText("");
      await loadResumes();
    } catch (err: any) {
      setError(err.response?.data?.detail || "Resume analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const parsed = selected?.parsed_data;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">AI Resume Intelligence</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Upload a PDF/DOCX resume or paste your resume text to extract canonical skills, experience, and completeness gaps.
        </p>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-sm flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}
      {successMsg && (
        <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-sm flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="glass-card p-6 space-y-4">
          <h2 className="font-semibold text-base flex items-center gap-2">
            <Upload className="w-4 h-4 text-indigo-400" />
            Upload PDF / DOCX Resume
          </h2>
          <label className="block border-2 border-dashed border-slate-300 dark:border-slate-700 hover:border-indigo-500 rounded-2xl p-8 text-center cursor-pointer transition-all">
            <FileText className="w-8 h-8 text-indigo-400 mx-auto mb-2" />
            <p className="text-sm font-medium">Click to choose PDF, DOCX, or TXT (max 5MB)</p>
            <p className="text-xs text-slate-500 mt-1">Automatically extracts skills &amp; updates your Skill Graph</p>
            <input
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={handleFileUpload}
              disabled={loading}
              className="hidden"
            />
          </label>
        </div>

        <form onSubmit={handlePasteAnalyze} className="glass-card p-6 space-y-4">
          <h2 className="font-semibold text-base flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-purple-400" />
            Or Paste Resume Content
          </h2>
          <textarea
            rows={5}
            value={pasteText}
            onChange={(e) => setPasteText(e.target.value)}
            placeholder="Paste your resume text here (Skills: Python, Java, MySQL, React, Git...)"
            className="input-field resize-none"
          />
          <button type="submit" disabled={loading} className="btn-primary w-full">
            {loading ? "Analyzing..." : "Analyze & Sync Skills"}
          </button>
        </form>
      </div>

      {parsed && (
        <div className="glass-card p-6 space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-4">
            <div>
              <h2 className="text-lg font-bold">{parsed.candidate_name || selected.filename}</h2>
              <p className="text-xs text-slate-500">
                File: {selected.filename} • Completeness Score:{" "}
                <span className="font-semibold text-indigo-400">{selected.completeness_score}%</span>
              </p>
            </div>
            {resumes.length > 1 && (
              <select
                value={selected.id}
                onChange={(e) => setSelected(resumes.find((r) => r.id === Number(e.target.value)))}
                className="input-field w-auto"
              >
                {resumes.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.filename} ({r.completeness_score}%)
                  </option>
                ))}
              </select>
            )}
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h3 className="text-sm font-semibold mb-2">Extracted Technical Skills ({parsed.technical_skills?.length || 0})</h3>
              <div className="flex flex-wrap gap-2">
                {(parsed.technical_skills || []).map((s: any) => (
                  <span
                    key={s.skill_id}
                    className="px-3 py-1 rounded-full text-xs font-medium bg-indigo-500/15 text-indigo-400 border border-indigo-500/20"
                  >
                    {s.skill_name} ({Math.round(s.confidence * 100)}%)
                  </span>
                ))}
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold mb-2">Resume Improvement Suggestions</h3>
              <ul className="space-y-1.5 text-sm text-slate-500 dark:text-slate-400">
                {(parsed.suggestions || []).length > 0 ? (
                  parsed.suggestions.map((sug: string, idx: number) => (
                    <li key={idx} className="flex items-start gap-2">
                      <span className="text-amber-400 mt-0.5">•</span>
                      <span>{sug}</span>
                    </li>
                  ))
                ) : (
                  <li className="text-emerald-400">Great resume structure! All key sections detected.</li>
                )}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
