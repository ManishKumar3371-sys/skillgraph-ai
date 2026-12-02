import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Award, CheckCircle2, XCircle } from "lucide-react";
import api from "../api/client";

export const AssessmentsPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const [catalogue, setCatalogue] = useState<any[]>([]);
  const [skillName, setSkillName] = useState(searchParams.get("skill") || "Python");
  const [quiz, setQuiz] = useState<any>(null);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [result, setResult] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [submitting, setSubmitting] = useState(false);

  const loadHistory = async () => {
    const res = await api.get("/assessments/history");
    setHistory(res.data);
  };

  useEffect(() => {
    api.get("/skills/catalogue").then((res) => setCatalogue(res.data));
    loadHistory();
  }, []);

  const startQuiz = async (targetSkill: string) => {
    setResult(null);
    setAnswers({});
    const res = await api.get(`/assessments/questions?skill_name=${encodeURIComponent(targetSkill)}`);
    setQuiz(res.data);
  };

  useEffect(() => {
    if (skillName) startQuiz(skillName);
  }, [skillName]);

  const submitQuiz = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await api.post("/assessments/submit", {
        skill_name: skillName,
        difficulty: "intermediate",
        answers,
      });
      setResult(res.data);
      await loadHistory();
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Evidence-Based Skill Assessments</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Pass ≥ 66% to upgrade a skill from self-reported to <span className="text-emerald-400 font-medium">assessment_verified</span>.
          </p>
        </div>
        <select
          value={skillName}
          onChange={(e) => setSkillName(e.target.value)}
          className="input-field w-full sm:w-64"
        >
          {catalogue.map((s) => (
            <option key={s.id} value={s.name}>
              {s.name} ({s.category})
            </option>
          ))}
        </select>
      </div>

      {result && (
        <div
          className={`glass-card p-6 border-2 ${
            result.passed ? "border-emerald-500/50" : "border-amber-500/50"
          }`}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              {result.passed ? (
                <CheckCircle2 className="w-7 h-7 text-emerald-400" />
              ) : (
                <XCircle className="w-7 h-7 text-amber-400" />
              )}
              <div>
                <h2 className="font-bold text-lg">
                  {result.skill_name}: {result.score_percent}% ({result.correct_answers}/{result.total_questions})
                </h2>
                <p className="text-xs text-slate-400">
                  {result.passed
                    ? "Skill verified! Your Skill Graph and Career Readiness Score have been updated."
                    : "Below 66% threshold. Review the explanations below and retry."}
                </p>
              </div>
            </div>
            <button onClick={() => startQuiz(skillName)} className="btn-secondary text-xs">
              Retake Quiz
            </button>
          </div>

          <div className="mt-4 space-y-2">
            {result.details.map((d: any) => (
              <div key={d.question_id} className="p-3 rounded-xl bg-slate-950/50 text-xs space-y-1">
                <p className="font-medium text-slate-200">{d.question}</p>
                <p className={d.is_correct ? "text-emerald-400" : "text-rose-400"}>
                  {d.is_correct ? "Correct" : "Incorrect"} — {d.explanation}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {quiz && !result && (
        <form onSubmit={submitQuiz} className="glass-card p-6 space-y-6">
          <div className="flex items-center gap-2">
            <Award className="w-5 h-5 text-indigo-400" />
            <h2 className="font-bold text-lg">{quiz.skill_name} Verification Quiz</h2>
          </div>

          {quiz.questions.map((q: any, idx: number) => (
            <div key={q.id} className="space-y-2.5">
              <p className="font-medium text-sm">
                {idx + 1}. {q.question}
              </p>
              <div className="grid sm:grid-cols-2 gap-2.5">
                {q.options.map((opt: string, optIdx: number) => {
                  const chosen = answers[q.id] === optIdx;
                  return (
                    <button
                      type="button"
                      key={optIdx}
                      onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: optIdx }))}
                      className={`p-3 rounded-xl text-left text-sm border transition-all ${
                        chosen
                          ? "bg-indigo-600/20 border-indigo-500 text-white"
                          : "bg-slate-50 dark:bg-slate-950/60 border-slate-200 dark:border-slate-800 hover:border-indigo-500/50"
                      }`}
                    >
                      {opt}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}

          <button
            type="submit"
            disabled={submitting || Object.keys(answers).length < quiz.questions.length}
            className="btn-primary"
          >
            {submitting ? "Grading..." : "Submit Assessment"}
          </button>
        </form>
      )}

      {history.length > 0 && (
        <div className="glass-card p-6">
          <h3 className="font-semibold text-base mb-3">Assessment History</h3>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {history.map((h) => (
              <div key={h.id} className="p-3 rounded-xl bg-slate-950/50 border border-slate-800 flex justify-between items-center text-sm">
                <div>
                  <p className="font-medium">{h.skill_name}</p>
                  <p className="text-xs text-slate-400">{h.correct_answers}/{h.total_questions} correct</p>
                </div>
                <span className={`font-bold ${h.passed ? "text-emerald-400" : "text-amber-400"}`}>
                  {h.score_percent}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
