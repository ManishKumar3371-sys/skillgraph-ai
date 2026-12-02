import React, { useEffect, useState } from "react";
import { MessageSquareCode, Play, Send } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export const InterviewsPage: React.FC = () => {
  const { user } = useAuth();
  const [interviewType, setInterviewType] = useState("technical");
  const [session, setSession] = useState<any>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const loadHistory = async () => {
    const res = await api.get("/interviews");
    setHistory(res.data);
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const startSession = async () => {
    setLoading(true);
    try {
      const res = await api.post("/interviews/start", {
        role_title: user?.target_role || "Software Developer",
        interview_type: interviewType,
      });
      setSession(res.data);
      setAnswers({});
    } finally {
      setLoading(false);
    }
  };

  const evaluate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!session) return;
    setLoading(true);
    try {
      const payload = {
        answers: session.questions.map((q: any) => ({
          question_id: q.id,
          answer: answers[q.id] || "",
        })),
      };
      const res = await api.post(`/interviews/${session.id}/evaluate`, payload);
      setSession(res.data);
      await loadHistory();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">AI Mock Interview Simulator</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Practice role-specific technical, HR, behavioral, and project interviews with structured rubric feedback.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={interviewType}
            onChange={(e) => setInterviewType(e.target.value)}
            className="input-field w-auto"
          >
            <option value="technical">Technical</option>
            <option value="hr">HR</option>
            <option value="behavioral">Behavioral</option>
            <option value="project">Project Deep-Dive</option>
          </select>
          <button onClick={startSession} disabled={loading} className="btn-primary">
            <Play className="w-4 h-4" />
            Start Interview
          </button>
        </div>
      </div>

      {session && (
        <div className="glass-card p-6 space-y-6">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center gap-2">
              <MessageSquareCode className="w-5 h-5 text-indigo-400" />
              <h2 className="font-bold text-base capitalize">
                {session.interview_type} Interview — {session.role_title}
              </h2>
            </div>
            {session.status === "completed" && (
              <span className="px-3 py-1 rounded-full bg-indigo-500/15 text-indigo-400 font-bold text-sm">
                Score: {session.overall_score}%
              </span>
            )}
          </div>

          {session.status !== "completed" ? (
            <form onSubmit={evaluate} className="space-y-5">
              {session.questions.map((q: any, idx: number) => (
                <div key={q.id} className="space-y-2">
                  <label className="block text-sm font-medium">
                    Q{idx + 1}. {q.question}
                  </label>
                  <textarea
                    rows={3}
                    required
                    value={answers[q.id] || ""}
                    onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                    placeholder="Write a clear, structured engineering answer..."
                    className="input-field resize-none"
                  />
                </div>
              ))}
              <button type="submit" disabled={loading} className="btn-primary">
                <Send className="w-4 h-4" />
                {loading ? "Evaluating..." : "Submit for Evaluation"}
              </button>
            </form>
          ) : (
            <div className="space-y-4">
              <p className="text-xs text-slate-400">{session.evaluation?.disclaimer}</p>
              <div className="grid md:grid-cols-2 gap-4">
                <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                  <h3 className="text-sm font-semibold text-emerald-400 mb-2">Strengths</h3>
                  <ul className="text-xs space-y-1 text-slate-300">
                    {(session.evaluation?.strengths || []).map((s: string, i: number) => (
                      <li key={i}>• {s}</li>
                    ))}
                  </ul>
                </div>
                <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/20">
                  <h3 className="text-sm font-semibold text-amber-400 mb-2">Areas to Improve</h3>
                  <ul className="text-xs space-y-1 text-slate-300">
                    {(session.evaluation?.improvements || []).map((s: string, i: number) => (
                      <li key={i}>• {s}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {history.length > 0 && (
        <div className="glass-card p-6">
          <h3 className="font-semibold text-base mb-3">Past Interview Sessions</h3>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {history.map((h) => (
              <div
                key={h.id}
                onClick={() => setSession(h)}
                className="p-3.5 rounded-xl bg-slate-950/50 border border-slate-800 hover:border-indigo-500/50 cursor-pointer flex justify-between items-center"
              >
                <div>
                  <p className="text-sm font-medium capitalize">{h.interview_type} Interview</p>
                  <p className="text-xs text-slate-400">{h.role_title}</p>
                </div>
                <span className="text-sm font-bold text-indigo-400">{h.overall_score}%</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
