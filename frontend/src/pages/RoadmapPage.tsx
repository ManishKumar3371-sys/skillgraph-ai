import React, { useEffect, useState } from "react";
import { CheckCircle2, Circle, ExternalLink, Map, Play, SkipForward, Sparkles } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

export const RoadmapPage: React.FC = () => {
  const { user } = useAuth();
  const [roadmaps, setRoadmaps] = useState<any[]>([]);
  const [active, setActive] = useState<any>(null);
  const [duration, setDuration] = useState<30 | 60 | 90>(30);
  const [generating, setGenerating] = useState(false);

  const loadRoadmaps = async () => {
    const res = await api.get("/roadmaps");
    setRoadmaps(res.data);
    if (res.data.length > 0) {
      setActive((prev: any) =>
        prev ? res.data.find((r: any) => r.id === prev.id) || res.data[0] : res.data[0]
      );
    }
  };

  useEffect(() => {
    loadRoadmaps();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const res = await api.post("/roadmaps/generate", {
        target_role: user?.target_role || "Software Developer",
        duration_days: duration,
        weekly_hours: user?.weekly_hours || 12,
      });
      setActive(res.data);
      await loadRoadmaps();
    } finally {
      setGenerating(false);
    }
  };

  const updateTask = async (taskId: number, status: "completed" | "pending" | "skipped") => {
    if (!active) return;
    const res = await api.patch(`/roadmaps/${active.id}/tasks/${taskId}`, {
      status,
      skip_reason: status === "skipped" ? "Skipped by user" : "",
    });
    setActive(res.data);
    setRoadmaps((prev) => prev.map((r) => (r.id === res.data.id ? res.data : r)));
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Personalized Learning Roadmap</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Prerequisite-ordered 30/60/90-day plans tailored to your current skill gaps and weekly hours.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={duration}
            onChange={(e) => setDuration(Number(e.target.value) as 30 | 60 | 90)}
            className="input-field w-auto"
          >
            <option value={30}>30-Day Plan</option>
            <option value={60}>60-Day Plan</option>
            <option value={90}>90-Day Plan</option>
          </select>
          <button onClick={handleGenerate} disabled={generating} className="btn-primary">
            <Sparkles className="w-4 h-4" />
            {generating ? "Generating..." : "Generate Roadmap"}
          </button>
        </div>
      </div>

      {active ? (
        <div className="space-y-4">
          <div className="glass-card p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <Map className="w-4 h-4 text-indigo-400" />
                <h2 className="font-bold text-lg">{active.title}</h2>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                Target: {active.target_role} • {active.tasks?.length || 0} tasks • Progress:{" "}
                <span className="text-indigo-400 font-semibold">{active.progress_percent}%</span>
              </p>
            </div>
            {roadmaps.length > 1 && (
              <select
                value={active.id}
                onChange={(e) => setActive(roadmaps.find((r) => r.id === Number(e.target.value)))}
                className="input-field w-auto"
              >
                {roadmaps.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.title} ({r.progress_percent}%)
                  </option>
                ))}
              </select>
            )}
          </div>

          <div className="w-full h-2.5 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 transition-all duration-300"
              style={{ width: `${active.progress_percent}%` }}
            />
          </div>

          <div className="space-y-3">
            {(active.tasks || []).map((t: any) => (
              <div
                key={t.id}
                className={`glass-card p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${
                  t.status === "completed" ? "opacity-75" : ""
                }`}
              >
                <div className="flex items-start gap-3">
                  <button
                    onClick={() => updateTask(t.id, t.status === "completed" ? "pending" : "completed")}
                    className="mt-0.5 text-indigo-400 hover:scale-110 transition"
                    title="Toggle completion"
                  >
                    {t.status === "completed" ? (
                      <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                    ) : (
                      <Circle className="w-5 h-5" />
                    )}
                  </button>
                  <div>
                    <div className="flex flex-wrap items-center gap-2 text-xs">
                      <span className="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-400 font-medium">
                        Week {t.week_number} • Day {t.day_number}
                      </span>
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 capitalize">
                        {t.task_type}
                      </span>
                      <span className="text-slate-500">{t.estimated_minutes} min</span>
                    </div>
                    <h3 className={`font-semibold text-sm mt-1 ${t.status === "completed" ? "line-through" : ""}`}>
                      {t.title}
                    </h3>
                    <p className="text-xs text-slate-400 mt-0.5">{t.description}</p>
                  </div>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  {t.resource_url && (
                    <a
                      href={t.resource_url}
                      target="_blank"
                      rel="noreferrer"
                      className="btn-secondary py-1.5 px-3 text-xs"
                    >
                      Resource
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                  {t.status === "pending" && (
                    <button
                      onClick={() => updateTask(t.id, "skipped")}
                      className="btn-secondary py-1.5 px-3 text-xs"
                      title="Skip task"
                    >
                      <SkipForward className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="glass-card p-12 text-center space-y-3">
          <Play className="w-10 h-10 text-indigo-400 mx-auto" />
          <h2 className="font-semibold text-lg">No Learning Roadmap Yet</h2>
          <p className="text-sm text-slate-400 max-w-md mx-auto">
            Click &ldquo;Generate Roadmap&rdquo; above to create a personalized 30, 60, or 90-day study plan based on your skill gaps.
          </p>
        </div>
      )}
    </div>
  );
};
