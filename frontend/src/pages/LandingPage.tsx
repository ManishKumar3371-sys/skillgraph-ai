import React from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  CheckCircle2,
  FileSearch,
  Map,
  Network,
  ShieldCheck,
  Sparkles,
  Target,
} from "lucide-react";

const FEATURES = [
  {
    icon: FileSearch,
    title: "AI Resume Intelligence",
    desc: "Upload PDF or DOCX resumes to extract skills, education, projects, and completeness gaps.",
  },
  {
    icon: Network,
    title: "Dynamic Skill Graph",
    desc: "Interactive DAG mapping prerequisites, dependencies, and your next unlocked skills.",
  },
  {
    icon: Target,
    title: "Explainable Skill Gap Engine",
    desc: "Compare your profile against target roles or custom JDs with a transparent readiness formula.",
  },
  {
    icon: Map,
    title: "30/60/90-Day Roadmaps",
    desc: "Prerequisite-ordered weekly milestones, daily tasks, and curated resources.",
  },
  {
    icon: Award,
    title: "Evidence-Based Verification",
    desc: "Distinguish self-reported skills from assessment-verified proficiency.",
  },
  {
    icon: ShieldCheck,
    title: "AI Mock Interviews",
    desc: "Role-specific technical, HR, behavioral, and project interviews with structured rubric feedback.",
  },
];

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-[#070B14] text-slate-100">
      <header className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shadow-lg shadow-indigo-500/25">
            <Sparkles className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-lg tracking-tight">SkillGraph AI</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="px-4 py-2 text-sm font-medium text-slate-300 hover:text-white transition">
            Sign In
          </Link>
          <Link to="/register" className="btn-primary">
            Get Started Free
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 pt-16 pb-24">
        <div className="text-center max-w-3xl mx-auto">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-xs font-medium mb-6">
            <Sparkles className="w-3.5 h-3.5" />
            AI Career Intelligence & Evidence-Based Skill Verification
          </div>
          <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight leading-tight bg-gradient-to-r from-white via-slate-200 to-indigo-300 bg-clip-text text-transparent">
            Build Your Skills. Understand Your Gaps. Navigate Your Career.
          </h1>
          <p className="mt-6 text-lg text-slate-400 leading-relaxed">
            Upload your resume, visualize your prerequisite skill graph, analyze real job descriptions,
            follow an adaptive 30/60/90-day roadmap, and verify your skills through objective assessments.
          </p>
          <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
            <Link to="/register" className="btn-primary px-6 py-3 text-base">
              Analyze My Career Readiness
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link to="/login" className="btn-secondary px-6 py-3 text-base bg-slate-900 border-slate-700 text-slate-200">
              Sign In to Dashboard
            </Link>
          </div>
        </div>

        {/* Workflow strip */}
        <div className="mt-16 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            "1. Upload Resume",
            "2. Map Skill Graph",
            "3. Analyze Role Gaps",
            "4. Verify & Grow",
          ].map((step) => (
            <div key={step} className="flex items-center gap-2.5 text-sm font-medium text-slate-200">
              <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
              <span>{step}</span>
            </div>
          ))}
        </div>

        {/* Feature grid */}
        <div className="mt-16 grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div
              key={title}
              className="p-6 rounded-2xl bg-slate-900/70 border border-slate-800/90 hover:border-indigo-500/40 transition-all"
            >
              <div className="w-10 h-10 rounded-xl bg-indigo-500/15 border border-indigo-500/25 flex items-center justify-center text-indigo-400 mb-4">
                <Icon className="w-5 h-5" />
              </div>
              <h3 className="font-semibold text-base text-white">{title}</h3>
              <p className="mt-2 text-sm text-slate-400 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
};
