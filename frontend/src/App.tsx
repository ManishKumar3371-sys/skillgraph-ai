import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { AnalyticsPage, SettingsPage } from "./pages/AnalyticsSettingsPage";
import { AssessmentsPage } from "./pages/AssessmentsPage";
import { AuthPage } from "./pages/AuthPage";
import { DashboardPage } from "./pages/DashboardPage";
import { InterviewsPage } from "./pages/InterviewsPage";
import { LandingPage } from "./pages/LandingPage";
import { ProjectsPortfolioPage } from "./pages/ProjectsPortfolioPage";
import { ResumePage } from "./pages/ResumePage";
import { SkillGapPage } from "./pages/SkillGapPage";
import { SkillGraphPage } from "./pages/SkillGraphPage";
import { RoadmapPage } from "./pages/RoadmapPage";

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen bg-[#070B14] flex items-center justify-center text-slate-400 text-sm">
        Loading SkillGraph AI...
      </div>
    );
  }
  return user ? <>{children}</> : <Navigate to="/login" replace />;
};

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<AuthPage mode="login" />} />
          <Route path="/register" element={<AuthPage mode="register" />} />
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/resume" element={<ResumePage />} />
            <Route path="/skill-graph" element={<SkillGraphPage />} />
            <Route path="/skill-gap" element={<SkillGapPage />} />
            <Route path="/roadmap" element={<RoadmapPage />} />
            <Route path="/assessments" element={<AssessmentsPage />} />
            <Route path="/interviews" element={<InterviewsPage />} />
            <Route path="/projects" element={<ProjectsPortfolioPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
