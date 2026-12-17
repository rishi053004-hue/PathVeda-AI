import React, { useEffect, useState } from 'react';
import { Scale, CheckCircle2, XCircle } from 'lucide-react';
import api from '../services/api';

export default function CompareRolesPage() {
  const [careers, setCareers] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [comparison, setComparison] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get('/careers').then(({ data }) => {
      const list = data.careers || [];
      setCareers(list);
      if (list.length >= 2) {
        setSelectedIds([list[0]._id, list[1]._id]);
      }
    });
  }, []);

  useEffect(() => {
    if (selectedIds.length < 2) return;
    setLoading(true);
    api
      .post('/careers/compare', { roleIds: selectedIds })
      .then(({ data }) => setComparison(data.comparison || []))
      .finally(() => setLoading(false));
  }, [selectedIds]);

  const toggleRole = (id) => {
    setSelectedIds((prev) => {
      if (prev.includes(id)) {
        return prev.length > 2 ? prev.filter((x) => x !== id) : prev;
      }
      if (prev.length >= 3) {
        return [...prev.slice(1), id];
      }
      return [...prev, id];
    });
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Side-by-Side Career Comparison</h2>
        <p className="text-sm text-slate-500">
          Select 2 or 3 career roles to compare your personalized ML match score, salary range, demand, and skill gaps.
        </p>
      </div>

      <div className="flex flex-wrap gap-2 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
        {careers.map((c) => {
          const active = selectedIds.includes(c._id);
          return (
            <button
              key={c._id}
              onClick={() => toggleRole(c._id)}
              className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
                active
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'border border-slate-200 bg-slate-50 text-slate-700 hover:border-indigo-300'
              }`}
            >
              {c.title}
            </button>
          );
        })}
      </div>

      {loading ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          Comparing roles...
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {comparison.map((item) => {
            const role = item.careerRole;
            return (
              <div key={role._id} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-700">
                      {role.domain}
                    </span>
                    <h3 className="mt-2 text-lg font-bold text-slate-900">{role.title}</h3>
                  </div>
                  <div className="rounded-xl bg-slate-900 px-3 py-1.5 text-center text-white">
                    <p className="text-lg font-extrabold">{item.matchScore}%</p>
                    <p className="text-[9px] uppercase text-slate-300">Match</p>
                  </div>
                </div>

                <div className="space-y-2 rounded-xl bg-slate-50 p-3.5 text-xs">
                  <div className="flex justify-between">
                    <span className="text-slate-500">Readiness Score</span>
                    <span className="font-bold text-emerald-700">{item.readinessScore}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">India Salary</span>
                    <span className="font-bold text-slate-800">{role.salaryRangeINR}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Global Salary</span>
                    <span className="font-bold text-slate-800">{role.salaryRangeUSD}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-500">Market Demand</span>
                    <span className="font-bold text-indigo-700">{role.demandLevel} ({role.growthRate})</span>
                  </div>
                </div>

                <div>
                  <p className="text-xs font-bold text-slate-700">Matched Skills</p>
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {item.matchedSkills.length ? (
                      item.matchedSkills.map((s) => (
                        <span key={s} className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700">
                          <CheckCircle2 className="h-3 w-3" /> {s}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-slate-400">None yet</span>
                    )}
                  </div>
                </div>

                <div>
                  <p className="text-xs font-bold text-slate-700">Missing / Developing</p>
                  <div className="mt-1.5 flex flex-wrap gap-1.5">
                    {item.missingSkills.slice(0, 5).map((g) => (
                      <span key={g.name} className="inline-flex items-center gap-1 rounded-full bg-rose-50 px-2 py-0.5 text-[11px] font-semibold text-rose-700">
                        <XCircle className="h-3 w-3" /> {g.name}
                      </span>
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
