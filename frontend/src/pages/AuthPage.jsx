import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  BrainCircuit,
  FileSearch,
  BarChart3,
  GraduationCap,
  ArrowRight,
  Shield,
  UserCheck,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState('login');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    fullName: '',
    email: '',
    password: '',
    college: 'Lakshmi Narain College of Technology, Bhopal',
    branch: 'CSE - AI & ML',
    semester: 6,
    graduationYear: 2027,
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      if (mode === 'login') {
        await login(form.email, form.password);
      } else {
        await register(form);
      }
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.error || 'Authentication failed. Please check credentials.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoLogin = async (email, password) => {
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.error || 'Demo login failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white flex flex-col lg:flex-row">
      {/* Left Hero Panel */}
      <div className="relative flex-1 overflow-hidden bg-gradient-to-br from-slate-950 via-indigo-950 to-slate-900 p-8 sm:p-12 lg:p-16 flex flex-col justify-between">
        <div className="absolute -left-24 -top-24 h-80 w-80 rounded-full bg-indigo-600/20 blur-3xl" />
        <div className="absolute -bottom-24 right-0 h-80 w-80 rounded-full bg-violet-600/20 blur-3xl" />

        <div className="relative z-10">
          <div className="inline-flex items-center gap-2.5 rounded-full border border-indigo-400/30 bg-indigo-500/10 px-4 py-1.5 text-xs font-semibold text-indigo-300">
            <GraduationCap className="h-4 w-4" />
            Python FastAPI + Scikit-learn + React ML Engine
          </div>
          <h1 className="mt-6 text-3xl font-extrabold tracking-tight sm:text-5xl leading-tight">
            PathVeda AI — <span className="bg-gradient-to-r from-indigo-400 to-cyan-300 bg-clip-text text-transparent">Career Compass &amp; Skill-Gap Engine</span>
          </h1>
          <p className="mt-4 max-w-xl text-base text-slate-300 leading-relaxed">
            Discover high-fit tech careers powered by TF-IDF Cosine Similarity & weighted skill-proficiency modeling. Analyze your resume for ATS readiness, bridge skill gaps, and follow an interactive learning roadmap.
          </p>

          <div className="mt-10 grid gap-4 sm:grid-cols-2 max-w-2xl">
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4 backdrop-blur-sm">
              <BrainCircuit className="h-6 w-6 text-indigo-400" />
              <h3 className="mt-2.5 text-sm font-bold">Explainable ML Predictions</h3>
              <p className="mt-1 text-xs text-slate-400">
                Transparent score breakdown across Skill Match, Interests, TF-IDF Similarity & Academic Fit.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4 backdrop-blur-sm">
              <FileSearch className="h-6 w-6 text-cyan-400" />
              <h3 className="mt-2.5 text-sm font-bold">NLP Resume ATS Analyzer</h3>
              <p className="mt-1 text-xs text-slate-400">
                Upload PDF, DOCX, or TXT resumes to auto-extract skills and score ATS completeness.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4 backdrop-blur-sm">
              <Sparkles className="h-6 w-6 text-violet-400" />
              <h3 className="mt-2.5 text-sm font-bold">Interactive Roadmaps & Mentor</h3>
              <p className="mt-1 text-xs text-slate-400">
                Stage-by-stage learning milestones, curated courses, mock quizzes, and AI Mentor chat.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-white/5 p-4 backdrop-blur-sm">
              <BarChart3 className="h-6 w-6 text-emerald-400" />
              <h3 className="mt-2.5 text-sm font-bold">Live Readiness Analytics</h3>
              <p className="mt-1 text-xs text-slate-400">
                Track aptitude radar, readiness trajectory, and side-by-side career comparisons.
              </p>
            </div>
          </div>
        </div>

        <p className="relative z-10 mt-10 text-xs text-slate-400">
          Built with Python 3.12, FastAPI, SQLAlchemy, Scikit-learn, React 18, Tailwind CSS &amp; Recharts.
        </p>
      </div>

      {/* Right Auth Card */}
      <div className="flex w-full items-center justify-center bg-slate-50 p-6 text-slate-900 lg:w-[480px] lg:p-12">
        <div className="w-full max-w-md">
          <div className="mb-6 flex rounded-xl bg-slate-200/80 p-1">
            <button
              type="button"
              onClick={() => {
                setMode('login');
                setError('');
              }}
              className={`flex-1 rounded-lg py-2 text-sm font-semibold transition ${
                mode === 'login' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
              }`}
            >
              Student / Admin Login
            </button>
            <button
              type="button"
              onClick={() => {
                setMode('register');
                setError('');
              }}
              className={`flex-1 rounded-lg py-2 text-sm font-semibold transition ${
                mode === 'register' ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-600'
              }`}
            >
              Create Account
            </button>
          </div>

          <h2 className="text-2xl font-bold text-slate-900">
            {mode === 'login' ? 'Welcome back' : 'Start your career assessment'}
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            {mode === 'login'
              ? 'Sign in to access your AI career dashboard and roadmap.'
              : 'Register your student profile in seconds.'}
          </p>

          {error && (
            <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            {mode === 'register' && (
              <>
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600">
                    Full Name
                  </label>
                  <input
                    type="text"
                    required
                    value={form.fullName}
                    onChange={(e) => setForm({ ...form, fullName: e.target.value })}
                    placeholder="e.g. Rishi Choubey"
                    className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
                  />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600">
                      Branch
                    </label>
                    <input
                      type="text"
                      value={form.branch}
                      onChange={(e) => setForm({ ...form, branch: e.target.value })}
                      className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600">
                      Graduation Year
                    </label>
                    <input
                      type="number"
                      value={form.graduationYear}
                      onChange={(e) => setForm({ ...form, graduationYear: e.target.value })}
                      className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500"
                    />
                  </div>
                </div>
              </>
            )}

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Email Address
              </label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                placeholder="student@lnct.ac.in"
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Password
              </label>
              <input
                type="password"
                required
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                placeholder="Minimum 6 characters"
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20"
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/25 transition hover:bg-indigo-700 disabled:opacity-60"
            >
              {submitting ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Student Account'}
              <ArrowRight className="h-4 w-4" />
            </button>
          </form>

          {/* 1-Click Demo Logins */}
          <div className="mt-8 border-t border-slate-200 pt-6">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Quick Demo Access (Pre-seeded SQLAlchemy DB)
            </p>
            <div className="mt-3 grid grid-cols-2 gap-3">
              <button
                type="button"
                disabled={submitting}
                onClick={() => handleDemoLogin('rishi@lnct.ac.in', 'Student@123')}
                className="flex items-center justify-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-3 py-2.5 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100"
              >
                <UserCheck className="h-4 w-4" />
                Demo Student
              </button>
              <button
                type="button"
                disabled={submitting}
                onClick={() => handleDemoLogin('admin@lnct.ac.in', 'Admin@123')}
                className="flex items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100"
              >
                <Shield className="h-4 w-4" />
                Demo Admin
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
