import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  TrendingUp,
  Award,
  FileCheck2,
  ArrowUpRight,
  Printer,
  RefreshCw,
  Bot,
  GitBranch,
  ClipboardCheck,
} from 'lucide-react';
import {
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  BarChart,
  Bar,
  Legend,
} from 'recharts';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function DashboardPage() {
  const { user, profile, refreshProfile } = useAuth();
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [runningModel, setRunningModel] = useState(false);

  const loadRecommendations = async () => {
    try {
      const { data } = await api.get('/recommendations/me');
      setRecommendations(data.recommendations || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRecommendations();
  }, []);

  const handleRunPrediction = async () => {
    setRunningModel(true);
    try {
      const { data } = await api.post('/recommendations/predict');
      setRecommendations(data.recommendations || []);
      await refreshProfile();
    } finally {
      setRunningModel(false);
    }
  };

  const topRec = recommendations[0];
  const aptitude = profile?.aptitudeScores || {};
  const radarData = [
    { metric: 'Analytical', score: aptitude.analytical || 70 },
    { metric: 'Coding', score: aptitude.coding || 70 },
    { metric: 'System Design', score: aptitude.systemDesign || 60 },
    { metric: 'Communication', score: aptitude.communication || 75 },
    { metric: 'Math & Stats', score: aptitude.mathStats || 68 },
  ];

  const historyData = (profile?.readinessHistory || []).map((item, idx) => ({
    label: item.date ? new Date(item.date).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' }) : `Step ${idx + 1}`,
    readiness: item.readinessScore,
    note: item.note,
  }));

  const barData = recommendations.slice(0, 5).map((r) => ({
    role: r.careerRole?.title?.split(' ').slice(0, 2).join(' ') || 'Role',
    Skill: r.breakdown?.skillMatch || 0,
    Interest: r.breakdown?.interestMatch || 0,
    TFIDF: r.breakdown?.tfidfSimilarity || 0,
  }));

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="flex flex-col gap-4 rounded-2xl bg-gradient-to-r from-indigo-600 via-violet-600 to-purple-600 p-6 text-white shadow-lg shadow-indigo-600/20 md:flex-row md:items-center md:justify-between">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold backdrop-blur-sm">
            <Sparkles className="h-3.5 w-3.5" />
            Hybrid ML Engine Active
          </span>
          <h2 className="mt-2.5 text-2xl font-bold">
            Welcome back, {user?.fullName?.split(' ')[0] || 'Student'}!
          </h2>
          <p className="mt-1 text-sm text-indigo-100">
            {profile?.degree} • {profile?.branch} • CGPA {profile?.cgpa ?? 'N/A'}
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5 no-print">
          <button
            onClick={handleRunPrediction}
            disabled={runningModel}
            className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-xs font-bold text-indigo-700 shadow transition hover:bg-indigo-50 disabled:opacity-60"
          >
            <RefreshCw className={`h-4 w-4 ${runningModel ? 'animate-spin' : ''}`} />
            {runningModel ? 'Running ML Model...' : 'Re-run AI Prediction'}
          </button>
          <button
            onClick={() => window.print()}
            className="inline-flex items-center gap-2 rounded-xl border border-white/30 bg-white/10 px-4 py-2.5 text-xs font-semibold text-white backdrop-blur-sm transition hover:bg-white/20"
          >
            <Printer className="h-4 w-4" />
            Export Career Report
          </button>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Top Career Match</span>
            <div className="rounded-xl bg-indigo-50 p-2 text-indigo-600">
              <Sparkles className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-slate-900">
            {loading ? '—' : `${topRec?.matchScore ?? 0}%`}
          </p>
          <p className="mt-1 truncate text-xs font-medium text-indigo-600">
            {topRec?.careerRole?.title || 'Complete assessment to predict'}
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Career Readiness</span>
            <div className="rounded-xl bg-emerald-50 p-2 text-emerald-600">
              <TrendingUp className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-slate-900">
            {loading ? '—' : `${topRec?.readinessScore ?? 0}%`}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Includes proficiency & roadmap progress
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">Verified & Tracked Skills</span>
            <div className="rounded-xl bg-violet-50 p-2 text-violet-600">
              <Award className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-slate-900">
            {profile?.skills?.length || 0}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Across {new Set((profile?.skills || []).map((s) => s.category)).size} technical domains
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">ATS Resume Score</span>
            <div className="rounded-xl bg-amber-50 p-2 text-amber-600">
              <FileCheck2 className="h-5 w-5" />
            </div>
          </div>
          <p className="mt-3 text-3xl font-extrabold text-slate-900">
            {profile?.resumeSummary?.atsScore ? `${profile.resumeSummary.atsScore}/100` : 'Not Uploaded'}
          </p>
          <Link to="/resume" className="mt-1 inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:underline">
            {profile?.resumeSummary?.atsScore ? 'Re-analyze resume' : 'Upload PDF/DOCX resume'}
            <ArrowUpRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Aptitude Radar */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-900">Aptitude & Competency Radar</h3>
              <p className="text-xs text-slate-500">Multi-axis profile strength used by ML scoring</p>
            </div>
            <Link to="/assessment" className="text-xs font-semibold text-indigo-600 hover:underline">
              Update Scores
            </Link>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData}>
                <PolarGrid stroke="#e2e8f0" />
                <PolarAngleAxis dataKey="metric" tick={{ fill: '#475569', fontSize: 12 }} />
                <PolarRadiusAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 10 }} />
                <Radar
                  name="Competency"
                  dataKey="score"
                  stroke="#4f46e5"
                  fill="#6366f1"
                  fillOpacity={0.35}
                />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Readiness Trajectory */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-900">Career Readiness Progress</h3>
              <p className="text-xs text-slate-500">Live score evolution as you close skill gaps & milestones</p>
            </div>
            <Link to="/roadmap" className="text-xs font-semibold text-indigo-600 hover:underline">
              Open Roadmap
            </Link>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={historyData.length ? historyData : [{ label: 'Today', readiness: topRec?.readinessScore || 30 }]}>
                <defs>
                  <linearGradient id="readinessGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 12 }} />
                <Tooltip />
                <Area
                  type="monotone"
                  dataKey="readiness"
                  stroke="#059669"
                  strokeWidth={2.5}
                  fill="url(#readinessGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Explainable ML Breakdown Chart + Quick Actions */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-2">
          <div className="mb-3 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-900">Explainable ML Signal Breakdown (Top 5 Roles)</h3>
              <p className="text-xs text-slate-500">Comparing Skill Overlap, Interest Alignment & TF-IDF Cosine Similarity</p>
            </div>
            <Link to="/recommendations" className="text-xs font-semibold text-indigo-600 hover:underline">
              View All Matches
            </Link>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={barData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="role" tick={{ fill: '#475569', fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fill: '#64748b', fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="Skill" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Interest" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="TFIDF" fill="#06b6d4" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Action Spotlight */}
        <div className="space-y-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-base font-bold text-slate-900">Top Recommendation Spotlight</h3>
            {topRec ? (
              <div className="mt-3 space-y-3">
                <div className="rounded-xl bg-indigo-50 p-3.5">
                  <p className="text-xs font-semibold text-indigo-600">{topRec.careerRole?.domain}</p>
                  <p className="text-lg font-bold text-slate-900">{topRec.careerRole?.title}</p>
                  <p className="mt-1 text-xs text-slate-600 leading-relaxed">{topRec.explanation}</p>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(topRec.missingSkills || []).slice(0, 4).map((g) => (
                    <span
                      key={g.name}
                      className="rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800"
                    >
                      Gap: {g.name}
                    </span>
                  ))}
                </div>
                <Link
                  to={`/roadmap?role=${topRec.careerRole?._id}`}
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-slate-800"
                >
                  <GitBranch className="h-4 w-4" />
                  Open Skill Gap & Roadmap
                </Link>
              </div>
            ) : (
              <p className="mt-3 text-sm text-slate-500">Complete an assessment to generate your AI career match.</p>
            )}
          </div>

          <div className="grid grid-cols-2 gap-3 no-print">
            <Link
              to="/assessment"
              className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-indigo-300"
            >
              <ClipboardCheck className="h-5 w-5 text-indigo-600" />
              <p className="mt-2 text-xs font-bold text-slate-900">Take Skill Quiz</p>
              <p className="text-[11px] text-slate-500">Verify coding & ML</p>
            </Link>
            <Link
              to="/mentor"
              className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-violet-300"
            >
              <Bot className="h-5 w-5 text-violet-600" />
              <p className="mt-2 text-xs font-bold text-slate-900">Ask AI Mentor</p>
              <p className="text-[11px] text-slate-500">4-week study plan</p>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
