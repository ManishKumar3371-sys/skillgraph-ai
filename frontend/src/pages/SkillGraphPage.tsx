import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Background,
  Controls,
  Edge,
  MarkerType,
  Node,
  ReactFlow,
} from "@xyflow/react";
import { Lock, Plus, Sparkles, Unlock } from "lucide-react";
import api from "../api/client";

const STATUS_STYLE: Record<string, { bg: string; border: string; badge: string }> = {
  verified: { bg: "#064e3b", border: "#10b981", badge: "Verified" },
  in_progress: { bg: "#1e1b4b", border: "#6366f1", badge: "In Progress" },
  beginner: { bg: "#451a03", border: "#f59e0b", badge: "Beginner" },
  missing: { bg: "#0f172a", border: "#475569", badge: "Missing" },
};

export const SkillGraphPage: React.FC = () => {
  const [graphData, setGraphData] = useState<any>(null);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [addLevel, setAddLevel] = useState(50);
  const [saving, setSaving] = useState(false);

  const loadGraph = async () => {
    const res = await api.get("/skills/graph");
    setGraphData(res.data);
  };

  useEffect(() => {
    loadGraph();
  }, []);

  const nodes: Node[] = (graphData?.nodes || []).map((n: any) => {
    const st = STATUS_STYLE[n.status] || STATUS_STYLE.missing;
    return {
      id: n.id,
      position: n.position,
      data: {
        label: (
          <div className="text-left">
            <div className="text-xs font-bold text-white">{n.name}</div>
            <div className="text-[10px] text-slate-300 mt-0.5">
              {n.category} • {n.level}% ({st.badge})
            </div>
          </div>
        ),
        raw: n,
      },
      style: {
        background: st.bg,
        border: `2px solid ${st.border}`,
        borderRadius: "12px",
        padding: "8px 12px",
        width: 205,
        color: "#fff",
      },
    };
  });

  const edges: Edge[] = (graphData?.edges || []).map((e: any) => ({
    id: e.id,
    source: e.source,
    target: e.target,
    animated: true,
    style: { stroke: "#6366f1", strokeWidth: 1.8 },
    markerEnd: { type: MarkerType.ArrowClosed, color: "#6366f1" },
  }));

  const handleSaveSkill = async () => {
    if (!selectedNode) return;
    setSaving(true);
    try {
      await api.post("/skills", {
        skill_name: selectedNode.name,
        level: addLevel,
        verification_status: "self_reported",
      });
      await loadGraph();
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Dynamic Skill Graph</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Directed prerequisite DAG powered by NetworkX. Click any skill node to inspect dependencies or update proficiency.
          </p>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <span className="px-2.5 py-1 rounded-full bg-emerald-500/15 text-emerald-400">Verified: {graphData?.stats?.verified_count ?? 0}</span>
          <span className="px-2.5 py-1 rounded-full bg-indigo-500/15 text-indigo-400">Learning: {graphData?.stats?.in_progress_count ?? 0}</span>
          <span className="px-2.5 py-1 rounded-full bg-slate-500/15 text-slate-400">Missing: {graphData?.stats?.missing_count ?? 0}</span>
        </div>
      </div>

      <div className="grid lg:grid-cols-4 gap-6">
        <div className="lg:col-span-3 glass-card overflow-hidden h-[560px]">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            fitView
            onNodeClick={(_, node: any) => {
              setSelectedNode(node.data.raw);
              setAddLevel(node.data.raw.level || 45);
            }}
          >
            <Background color="#334155" gap={20} />
            <Controls />
          </ReactFlow>
        </div>

        <div className="space-y-4">
          {selectedNode ? (
            <div className="glass-card p-5 space-y-4">
              <div>
                <span className="text-xs font-medium text-indigo-400">{selectedNode.category}</span>
                <h3 className="text-lg font-bold">{selectedNode.name}</h3>
                <p className="text-xs text-slate-400 mt-1">{selectedNode.description}</p>
              </div>

              <div className="text-xs space-y-1">
                <p className="font-semibold">Prerequisites:</p>
                {selectedNode.prerequisites?.length > 0 ? (
                  <p className="text-slate-400">{selectedNode.prerequisites.join(", ")}</p>
                ) : (
                  <p className="text-emerald-400">Root skill (no prerequisites)</p>
                )}
              </div>

              <div>
                <label className="block text-xs font-medium mb-1">
                  Self-Reported Level: {addLevel}%
                </label>
                <input
                  type="range"
                  min={10}
                  max={100}
                  value={addLevel}
                  onChange={(e) => setAddLevel(Number(e.target.value))}
                  className="w-full accent-indigo-500"
                />
              </div>

              <button onClick={handleSaveSkill} disabled={saving} className="btn-primary w-full">
                <Plus className="w-4 h-4" />
                {saving ? "Saving..." : "Save to My Profile"}
              </button>

              <Link
                to={`/assessments?skill=${encodeURIComponent(selectedNode.name)}`}
                className="btn-secondary w-full"
              >
                Verify via Assessment
              </Link>
            </div>
          ) : (
            <div className="glass-card p-5 text-sm text-slate-400">
              Click any node in the graph to inspect prerequisites, update your level, or take a verification quiz.
            </div>
          )}

          <div className="glass-card p-5 space-y-3">
            <h3 className="font-semibold text-sm flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-indigo-400" />
              Next Recommended Skills
            </h3>
            <div className="space-y-2">
              {(graphData?.recommended_next || []).map((r: any) => (
                <div
                  key={r.skill_id}
                  className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2"
                >
                  <div className="min-w-0">
                    <p className="text-xs font-semibold truncate">{r.name}</p>
                    <p className="text-[11px] text-slate-500 truncate">{r.reason}</p>
                  </div>
                  {r.unlocked ? (
                    <Unlock className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                  ) : (
                    <Lock className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
