import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Layout from './components/Layout';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import AssessmentPage from './pages/AssessmentPage';
import RecommendationsPage from './pages/RecommendationsPage';
import SkillGapRoadmapPage from './pages/SkillGapRoadmapPage';
import ResumeAnalyzerPage from './pages/ResumeAnalyzerPage';
import CompareRolesPage from './pages/CompareRolesPage';
import MentorChatPage from './pages/MentorChatPage';
import CoursesCatalogPage from './pages/CoursesCatalogPage';
import ProfilePage from './pages/ProfilePage';
import AdminPage from './pages/AdminPage';

function ProtectedRoute({ children, adminOnly = false }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm font-semibold text-slate-600">
        Loading PathVeda AI...
      </div>
    );
  }
  if (!user) return <Navigate to="/auth" replace />;
  if (adminOnly && user.role !== 'admin') return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/auth" element={<AuthPage />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route index element={<DashboardPage />} />
            <Route path="assessment" element={<AssessmentPage />} />
            <Route path="recommendations" element={<RecommendationsPage />} />
            <Route path="roadmap" element={<SkillGapRoadmapPage />} />
            <Route path="resume" element={<ResumeAnalyzerPage />} />
            <Route path="compare" element={<CompareRolesPage />} />
            <Route path="mentor" element={<MentorChatPage />} />
            <Route path="courses" element={<CoursesCatalogPage />} />
            <Route path="profile" element={<ProfilePage />} />
            <Route
              path="admin"
              element={
                <ProtectedRoute adminOnly>
                  <AdminPage />
                </ProtectedRoute>
              }
            />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
