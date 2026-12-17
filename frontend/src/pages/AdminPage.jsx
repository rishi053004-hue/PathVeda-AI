import React, { useEffect, useState } from 'react';
import { ShieldCheck, PlusCircle, Users, Briefcase, BookOpen, BarChart2 } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import api from '../services/api';

export default function AdminPage() {
  const [analytics, setAnalytics] = useState(null);
  const [roleForm, setRoleForm] = useState({
    title: '',
    domain: 'Artificial Intelligence & ML',
    salaryRangeINR: '8 LPA - 22 LPA',
    demandLevel: 'High',
    description: '',
    skillsText: 'Python, Machine Learning, SQL',
  });
  const [statusMsg, setStatusMsg] = useState('');

  const loadAnalytics = async () => {
    const { data } = await api.get('/admin/analytics');
    setAnalytics(data);
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const handleAddRole = async (e) => {
    e.preventDefault();
    const requiredSkills = roleForm.skillsText
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((name) => ({ name, targetLevel: 4, weight: 2, isCore: true }));

    await api.post('/admin/careers', {
      ...roleForm,
      requiredSkills,
      interests: [roleForm.domain],
      keywords: requiredSkills.map((s) => s.name.toLowerCase()),
    });

    setRoleForm({
      title: '',
      domain: 'Artificial Intelligence & ML',
      salaryRangeINR: '8 LPA - 22 LPA',
      demandLevel: 'High',
      description: '',
      skillsText: 'Python, Machine Learning, SQL',
    });
    setStatusMsg('Career role added to MongoDB catalogue!');
    await loadAnalytics();
    setTimeout(() => setStatusMsg(''), 3000);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <div className="rounded-xl bg-slate-900 p-2.5 text-white">
          <ShieldCheck className="h-6 w-6" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Administrator Analytics & Catalogue</h2>
          <p className="text-sm text-slate-500">
            Monitor institutional student trends and maintain the career-role catalogue.
          </p>
        </div>
      </div>

      {analytics && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <Users className="h-5 w-5 text-indigo-600" />
              <p className="mt-2 text-2xl font-extrabold text-slate-900">{analytics.stats.totalStudents}</p>
              <p className="text-xs text-slate-500">Registered Students</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <Briefcase className="h-5 w-5 text-emerald-600" />
              <p className="mt-2 text-2xl font-extrabold text-slate-900">{analytics.stats.totalRoles}</p>
              <p className="text-xs text-slate-500">Career Roles in Catalogue</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <BookOpen className="h-5 w-5 text-violet-600" />
              <p className="mt-2 text-2xl font-extrabold text-slate-900">{analytics.stats.totalResources}</p>
              <p className="text-xs text-slate-500">Curated Courses</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <BarChart2 className="h-5 w-5 text-amber-600" />
              <p className="mt-2 text-2xl font-extrabold text-slate-900">{analytics.stats.avgMatchScore}%</p>
              <p className="text-xs text-slate-500">Avg Student Match Score</p>
            </div>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <h3 className="text-base font-bold text-slate-900">Top Student Skills Across Campus</h3>
              <div className="mt-4 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.topSkills}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#4f46e5" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <form onSubmit={handleAddRole} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-3.5">
              <h3 className="flex items-center gap-2 text-base font-bold text-slate-900">
                <PlusCircle className="h-5 w-5 text-indigo-600" />
                Add New Career Role to Catalogue
              </h3>
              <input
                type="text"
                required
                placeholder="Role Title (e.g. Robotics Software Engineer)"
                value={roleForm.title}
                onChange={(e) => setRoleForm({ ...roleForm, title: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
              />
              <div className="grid grid-cols-2 gap-3">
                <input
                  type="text"
                  placeholder="Domain"
                  value={roleForm.domain}
                  onChange={(e) => setRoleForm({ ...roleForm, domain: e.target.value })}
                  className="rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
                />
                <input
                  type="text"
                  placeholder="Salary Range (INR)"
                  value={roleForm.salaryRangeINR}
                  onChange={(e) => setRoleForm({ ...roleForm, salaryRangeINR: e.target.value })}
                  className="rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
                />
              </div>
              <input
                type="text"
                placeholder="Required skills (comma separated)"
                value={roleForm.skillsText}
                onChange={(e) => setRoleForm({ ...roleForm, skillsText: e.target.value })}
                className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
              />
              <textarea
                rows={3}
                required
                placeholder="Role description..."
                value={roleForm.description}
                onChange={(e) => setRoleForm({ ...roleForm, description: e.target.value })}
                className="w-full rounded-xl border border-slate-300 p-3 text-sm outline-none focus:border-indigo-500"
              />
              {statusMsg && <p className="text-xs font-semibold text-emerald-600">{statusMsg}</p>}
              <button
                type="submit"
                className="w-full rounded-xl bg-slate-900 py-2.5 text-sm font-semibold text-white hover:bg-slate-800"
              >
                Create Career Role
              </button>
            </form>
          </div>
        </>
      )}
    </div>
  );
}
