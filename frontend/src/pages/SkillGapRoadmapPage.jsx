import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  CheckCircle2,
  Circle,
  AlertCircle,
  ExternalLink,
  BookOpen,
  Clock,
  ChevronDown,
  ChevronUp,
  HelpCircle,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function SkillGapRoadmapPage() {
  const { profile, refreshProfile } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const [careers, setCareers] = useState([]);
  const [selectedRoleId, setSelectedRoleId] = useState('');
  const [gapData, setGapData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [openQuestion, setOpenQuestion] = useState(null);

  useEffect(() => {
    api.get('/careers').then(({ data }) => {
      const list = data.careers || [];
      setCareers(list);
      const paramId = searchParams.get('role');
      const targetId = profile?.targetRole?._id || profile?.targetRole;
      const initial = paramId || targetId || list[0]?._id || '';
      setSelectedRoleId(initial);
    });
  }, [profile?.targetRole]);

  useEffect(() => {
    if (!selectedRoleId) return;
    setLoading(true);
    api
      .get(`/careers/${selectedRoleId}/skill-gap`)
      .then(({ data }) => setGapData(data))
      .finally(() => setLoading(false));
  }, [selectedRoleId]);

  const handleRoleChange = (id) => {
    setSelectedRoleId(id);
    setSearchParams({ role: id });
  };

  const handleToggleStep = async (stepId) => {
    const { data } = await api.post('/students/me/roadmap-toggle', {
      roleId: selectedRoleId,
      stepId,
    });
    setGapData((prev) => ({
      ...prev,
      completedStepIds: data.completedStepIds,
      gap: data.gap,
    }));
    await refreshProfile();
  };

  const career = gapData?.career;
  const gap = gapData?.gap;
  const completedSet = new Set(gapData?.completedStepIds || []);

  return (
    <div className="space-y-6">
      {/* Header & Role Selector */}
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Skill Gap Analysis & Learning Roadmap</h2>
          <p className="text-sm text-slate-500">
            Compare your current profile against role requirements and check off milestones to boost readiness.
          </p>
        </div>
        <div className="w-full md:w-80">
          <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-500">
            Select Target Career Role
          </label>
          <select
            value={selectedRoleId}
            onChange={(e) => handleRoleChange(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 bg-slate-50 px-3.5 py-2.5 text-sm font-semibold text-slate-800 outline-none focus:border-indigo-500"
          >
            {careers.map((c) => (
              <option key={c._id} value={c._id}>
                {c.title} ({c.domain})
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading || !gap ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-12 text-center text-sm text-slate-500">
          Calculating skill gap matrix...
        </div>
      ) : (
        <>
          {/* Readiness Summary */}
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">Overall Role Readiness</p>
              <p className="mt-2 text-3xl font-extrabold text-indigo-600">{gap.readinessScore}%</p>
              <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-100">
                <div className="h-full rounded-full bg-indigo-600 transition-all" style={{ width: `${gap.readinessScore}%` }} />
              </div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">Skills Matched vs Gaps</p>
              <p className="mt-2 text-3xl font-extrabold text-slate-900">
                <span className="text-emerald-600">{gap.matchedSkills.length}</span> /{' '}
                <span className="text-amber-600">{gap.combinedGaps.length}</span>
              </p>
              <p className="mt-1 text-xs text-slate-500">
                {gap.missingSkills.length} missing • {gap.developingSkills.length} developing
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">Roadmap Milestones</p>
              <p className="mt-2 text-3xl font-extrabold text-slate-900">
                {gap.completedSteps} / {gap.totalRoadmapSteps}
              </p>
              <p className="mt-1 text-xs text-slate-500">{gap.roadmapCompletionPct}% stages completed</p>
            </div>
          </div>

          {/* Skill Gap Grid */}
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="text-base font-bold text-slate-900">Skill Gap Breakdown (G = R − S)</h3>
              <div className="mt-4 space-y-3">
                {gap.missingSkills.map((sk) => (
                  <div key={sk.name} className="flex items-center justify-between rounded-xl border border-rose-200 bg-rose-50/70 px-4 py-3">
                    <div className="flex items-center gap-2.5">
                      <AlertCircle className="h-4 w-4 text-rose-600" />
                      <div>
                        <p className="text-sm font-bold text-slate-900">{sk.name}</p>
                        <p className="text-[11px] text-rose-700">Missing • Target Level {sk.targetLevel}/5</p>
                      </div>
                    </div>
                    <span className="rounded-full bg-rose-100 px-2.5 py-0.5 text-[11px] font-bold text-rose-700">
                      Priority Gap
                    </span>
                  </div>
                ))}

                {gap.developingSkills.map((sk) => (
                  <div key={sk.name} className="flex items-center justify-between rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-3">
                    <div className="flex items-center gap-2.5">
                      <AlertCircle className="h-4 w-4 text-amber-600" />
                      <div>
                        <p className="text-sm font-bold text-slate-900">{sk.name}</p>
                        <p className="text-[11px] text-amber-800">
                          Developing • Current {sk.currentLevel}/5 → Target {sk.targetLevel}/5
                        </p>
                      </div>
                    </div>
                    <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-bold text-amber-800">
                      Level Up
                    </span>
                  </div>
                ))}

                {gap.matchedSkills.map((sk) => (
                  <div key={sk.name} className="flex items-center justify-between rounded-xl border border-emerald-200 bg-emerald-50/70 px-4 py-3">
                    <div className="flex items-center gap-2.5">
                      <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                      <div>
                        <p className="text-sm font-bold text-slate-900">{sk.name}</p>
                        <p className="text-[11px] text-emerald-700">
                          Strong • Your Level {sk.currentLevel}/5 (Target {sk.targetLevel}/5)
                        </p>
                      </div>
                    </div>
                    <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-bold text-emerald-700">
                      Ready
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Interactive Staged Roadmap */}
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="text-base font-bold text-slate-900">Interactive Learning Roadmap</h3>
              <p className="text-xs text-slate-500">Check off milestones as you complete them — readiness updates live.</p>

              <div className="mt-4 space-y-4">
                {(career?.roadmapStages || []).map((stage) => (
                  <div key={stage.stageNumber} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                        Stage {stage.stageNumber} • {stage.durationWeeks} Weeks
                      </span>
                    </div>
                    <h4 className="mt-1 text-sm font-bold text-slate-900">{stage.title}</h4>
                    <p className="mt-0.5 text-xs text-slate-500">{stage.description}</p>

                    <div className="mt-3 space-y-2">
                      {(stage.steps || []).map((step) => {
                        const done = completedSet.has(step.stepId);
                        return (
                          <button
                            key={step.stepId}
                            type="button"
                            onClick={() => handleToggleStep(step.stepId)}
                            className={`flex w-full items-start gap-3 rounded-xl border p-3 text-left transition ${
                              done
                                ? 'border-emerald-200 bg-emerald-50 text-emerald-950'
                                : 'border-slate-200 bg-white hover:border-indigo-300'
                            }`}
                          >
                            {done ? (
                              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                            ) : (
                              <Circle className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                            )}
                            <div className="flex-1">
                              <p className={`text-xs font-semibold ${done ? 'line-through text-emerald-700' : 'text-slate-900'}`}>
                                {step.title}
                              </p>
                              <div className="mt-1 flex items-center gap-2 text-[11px] text-slate-500">
                                <span className="rounded bg-slate-100 px-1.5 py-0.5 font-medium">{step.skillName}</span>
                                <span>{step.type}</span>
                                <span className="inline-flex items-center gap-1">
                                  <Clock className="h-3 w-3" /> {step.estimatedHours}h
                                </span>
                              </div>
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Recommended Courses for Missing Skills */}
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="flex items-center gap-2">
              <BookOpen className="h-5 w-5 text-indigo-600" />
              <h3 className="text-base font-bold text-slate-900">Recommended Courses to Bridge Your Gaps</h3>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {(gapData.resources || []).map((res) => (
                <a
                  key={res._id}
                  href={res.url}
                  target="_blank"
                  rel="noreferrer"
                  className="group flex flex-col justify-between rounded-xl border border-slate-200 bg-slate-50 p-4 transition hover:border-indigo-300 hover:bg-white"
                >
                  <div>
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 font-bold text-indigo-700">
                        {res.skillName}
                      </span>
                      <span className="font-semibold text-emerald-700">
                        {res.isFree ? 'Free' : 'Paid'} • {res.level}
                      </span>
                    </div>
                    <h4 className="mt-2.5 text-sm font-bold text-slate-900 group-hover:text-indigo-600">
                      {res.title}
                    </h4>
                    <p className="mt-1 text-xs text-slate-500">{res.provider}</p>
                  </div>
                  <div className="mt-3 flex items-center justify-between text-xs font-semibold text-indigo-600">
                    <span>{res.format} • {res.durationHours}h</span>
                    <ExternalLink className="h-3.5 w-3.5" />
                  </div>
                </a>
              ))}
            </div>
          </div>

          {/* Role-Specific Interview Questions */}
          {(career?.interviewQuestions || []).length > 0 && (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex items-center gap-2">
                <HelpCircle className="h-5 w-5 text-violet-600" />
                <h3 className="text-base font-bold text-slate-900">Interview & Viva Prep Questions for {career.title}</h3>
              </div>
              <div className="mt-4 space-y-2.5">
                {career.interviewQuestions.map((iq, i) => {
                  const isOpen = openQuestion === i;
                  return (
                    <div key={i} className="rounded-xl border border-slate-200 bg-slate-50">
                      <button
                        type="button"
                        onClick={() => setOpenQuestion(isOpen ? null : i)}
                        className="flex w-full items-center justify-between p-4 text-left"
                      >
                        <div>
                          <span className="mr-2 rounded bg-violet-100 px-2 py-0.5 text-[10px] font-bold text-violet-700">
                            {iq.difficulty} • {iq.topic}
                          </span>
                          <p className="mt-1 text-sm font-semibold text-slate-900">{iq.question}</p>
                        </div>
                        {isOpen ? <ChevronUp className="h-4 w-4 text-slate-500" /> : <ChevronDown className="h-4 w-4 text-slate-500" />}
                      </button>
                      {isOpen && (
                        <div className="border-t border-slate-200 bg-white p-4 text-xs leading-relaxed text-slate-700">
                          <span className="font-bold text-emerald-700">Suggested Answer: </span>
                          {iq.sampleAnswer}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
