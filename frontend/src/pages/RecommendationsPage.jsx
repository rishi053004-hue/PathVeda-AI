import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  RefreshCw,
  Target,
  GitBranch,
  Star,
  TrendingUp,
  Briefcase,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function RecommendationsPage() {
  const { profile, refreshProfile } = useAuth();
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [predicting, setPredicting] = useState(false);

  const load = async () => {
    try {
      const { data } = await api.get('/recommendations/me');
      setRecommendations(data.recommendations || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handlePredict = async () => {
    setPredicting(true);
    try {
      const { data } = await api.post('/recommendations/predict');
      setRecommendations(data.recommendations || []);
      await refreshProfile();
    } finally {
      setPredicting(false);
    }
  };

  const handleSetTarget = async (roleId) => {
    await api.post('/students/me/save-role', { roleId, setAsTarget: true });
    await refreshProfile();
  };

  const handleFeedback = async (recId, rating) => {
    const { data } = await api.post(`/recommendations/${recId}/feedback`, { rating });
    setRecommendations((prev) =>
      prev.map((r) => (r._id === recId ? { ...r, feedbackRating: data.recommendation.feedbackRating } : r))
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Explainable AI Career Predictions</h2>
          <p className="text-sm text-slate-500">
            Ranked via Hybrid Feature Scoring (48% Skill + 22% Interest + 20% TF-IDF Cosine + 10% Academic Profile).
          </p>
        </div>
        <button
          onClick={handlePredict}
          disabled={predicting}
          className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-xs font-bold text-white shadow-md shadow-indigo-600/20 transition hover:bg-indigo-700 disabled:opacity-60"
        >
          <RefreshCw className={`h-4 w-4 ${predicting ? 'animate-spin' : ''}`} />
          {predicting ? 'Computing Vectors...' : 'Refresh ML Predictions'}
        </button>
      </div>

      {loading ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center text-sm text-slate-500">
          Loading AI career predictions...
        </div>
      ) : (
        <div className="grid gap-5 lg:grid-cols-2">
          {recommendations.map((rec, idx) => {
            const role = rec.careerRole || {};
            const isTarget = String(profile?.targetRole?._id || profile?.targetRole) === String(role._id);
            return (
              <div
                key={rec._id}
                className={`rounded-2xl border bg-white p-6 shadow-sm transition ${
                  idx === 0 ? 'border-indigo-300 ring-2 ring-indigo-500/10' : 'border-slate-200'
                }`}
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-slate-900 px-2.5 py-0.5 text-[11px] font-bold text-white">
                        #{idx + 1} Match
                      </span>
                      <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-700">
                        {role.domain}
                      </span>
                      <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700">
                        {role.demandLevel} Demand ({role.growthRate})
                      </span>
                    </div>
                    <h3 className="mt-2.5 text-xl font-bold text-slate-900">{role.title}</h3>
                    <p className="mt-1 text-xs text-slate-500">{role.tagline}</p>
                  </div>

                  <div className="shrink-0 text-right">
                    <div className="rounded-2xl bg-indigo-50 px-3.5 py-2 text-center">
                      <p className="text-2xl font-extrabold text-indigo-700">{rec.matchScore}%</p>
                      <p className="text-[10px] font-bold uppercase text-indigo-500">Match Score</p>
                    </div>
                  </div>
                </div>

                {/* XAI Breakdown Bars */}
                <div className="mt-4 grid grid-cols-2 gap-3 rounded-xl bg-slate-50 p-3.5 sm:grid-cols-4">
                  {[
                    { label: 'Skill Fit', val: rec.breakdown?.skillMatch ?? 0, color: 'bg-indigo-600' },
                    { label: 'Interests', val: rec.breakdown?.interestMatch ?? 0, color: 'bg-violet-600' },
                    { label: 'TF-IDF NLP', val: rec.breakdown?.tfidfSimilarity ?? 0, color: 'bg-cyan-600' },
                    { label: 'Readiness', val: rec.readinessScore ?? 0, color: 'bg-emerald-600' },
                  ].map((m) => (
                    <div key={m.label}>
                      <div className="flex justify-between text-[11px] font-semibold text-slate-600">
                        <span>{m.label}</span>
                        <span>{m.val}%</span>
                      </div>
                      <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-slate-200">
                        <div className={`h-full rounded-full ${m.color}`} style={{ width: `${m.val}%` }} />
                      </div>
                    </div>
                  ))}
                </div>

                <p className="mt-3 text-xs leading-relaxed text-slate-700">
                  <span className="font-bold text-slate-900">Why AI recommended this:</span> {rec.explanation}
                </p>

                <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-slate-600">
                  <span className="inline-flex items-center gap-1 font-semibold">
                    <Briefcase className="h-3.5 w-3.5 text-slate-400" />
                    {role.salaryRangeINR}
                  </span>
                  <span className="inline-flex items-center gap-1 font-semibold">
                    <TrendingUp className="h-3.5 w-3.5 text-emerald-500" />
                    Top Hiring: {(role.topCompanies || []).slice(0, 3).join(', ')}
                  </span>
                </div>

                {/* Matched vs Missing */}
                <div className="mt-4 flex flex-wrap gap-1.5">
                  {(rec.matchedSkills || []).slice(0, 4).map((s) => (
                    <span
                      key={s}
                      className="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700"
                    >
                      <CheckCircle2 className="h-3 w-3" />
                      {s}
                    </span>
                  ))}
                  {(rec.missingSkills || []).slice(0, 3).map((g) => (
                    <span
                      key={g.name}
                      className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800"
                    >
                      <AlertTriangle className="h-3 w-3" />
                      Gap: {g.name}
                    </span>
                  ))}
                </div>

                {/* Actions + Feedback */}
                <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
                  <div className="flex items-center gap-2">
                    <Link
                      to={`/roadmap?role=${role._id}`}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-800"
                    >
                      <GitBranch className="h-3.5 w-3.5" />
                      Skill Gap & Roadmap
                    </Link>
                    <button
                      onClick={() => handleSetTarget(role._id)}
                      className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
                        isTarget
                          ? 'bg-emerald-100 text-emerald-800'
                          : 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                      }`}
                    >
                      <Target className="h-3.5 w-3.5" />
                      {isTarget ? 'Active Target' : 'Set Target'}
                    </button>
                  </div>

                  {/* Relevance Feedback Loop */}
                  <div className="flex items-center gap-1">
                    <span className="mr-1 text-[11px] text-slate-400">Rate fit:</span>
                    {[1, 2, 3, 4, 5].map((star) => (
                      <button
                        key={star}
                        onClick={() => handleFeedback(rec._id, star)}
                        className="p-0.5"
                        title={`Rate ${star}/5`}
                      >
                        <Star
                          className={`h-4 w-4 ${
                            (rec.feedbackRating || 0) >= star
                              ? 'fill-amber-400 text-amber-400'
                              : 'text-slate-300 hover:text-amber-300'
                          }`}
                        />
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
