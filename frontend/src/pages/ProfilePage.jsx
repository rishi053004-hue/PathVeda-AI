import React, { useEffect, useState } from 'react';
import { Save, CheckCircle2 } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';

export default function ProfilePage() {
  const { user, profile, refreshProfile } = useAuth();
  const [form, setForm] = useState({
    college: '',
    degree: 'B.Tech',
    branch: '',
    semester: 6,
    graduationYear: 2027,
    cgpa: 8.0,
    bio: '',
    careerGoals: '',
  });
  const [savedMsg, setSavedMsg] = useState('');

  useEffect(() => {
    if (profile) {
      setForm({
        college: profile.college || '',
        degree: profile.degree || 'B.Tech',
        branch: profile.branch || '',
        semester: profile.semester || 6,
        graduationYear: profile.graduationYear || 2027,
        cgpa: profile.cgpa ?? 8.0,
        bio: profile.bio || '',
        careerGoals: profile.careerGoals || '',
      });
    }
  }, [profile]);

  const handleSave = async (e) => {
    e.preventDefault();
    await api.put('/students/me', form);
    await refreshProfile();
    setSavedMsg('Profile saved to database!');
    setTimeout(() => setSavedMsg(''), 3000);
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Student Academic Profile</h2>
        <p className="text-sm text-slate-500">
          Keep your academic details, CGPA, and career bio updated for accurate recommendation scoring.
        </p>
      </div>

      <form onSubmit={handleSave} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex items-center gap-4 border-b border-slate-100 pb-4">
          <div
            className="flex h-12 w-12 items-center justify-center rounded-2xl text-lg font-bold text-white"
            style={{ backgroundColor: user?.avatarColor || '#6366f1' }}
          >
            {(user?.fullName || 'S').charAt(0).toUpperCase()}
          </div>
          <div>
            <h3 className="text-base font-bold text-slate-900">{user?.fullName}</h3>
            <p className="text-xs text-slate-500">{user?.email}</p>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-xs font-semibold text-slate-600">Institution / College</label>
            <input
              type="text"
              value={form.college}
              onChange={(e) => setForm({ ...form, college: e.target.value })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600">Degree</label>
            <input
              type="text"
              value={form.degree}
              onChange={(e) => setForm({ ...form, degree: e.target.value })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-600">Branch / Specialization</label>
            <input
              type="text"
              value={form.branch}
              onChange={(e) => setForm({ ...form, branch: e.target.value })}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2 text-sm outline-none focus:border-indigo-500"
            />
          </div>
          <div className="grid grid-cols-3 gap-2">
            <div>
              <label className="block text-xs font-semibold text-slate-600">Semester</label>
              <input
                type="number"
                min="1"
                max="8"
                value={form.semester}
                onChange={(e) => setForm({ ...form, semester: Number(e.target.value) })}
                className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-2 text-sm outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600">Grad Year</label>
              <input
                type="number"
                value={form.graduationYear}
                onChange={(e) => setForm({ ...form, graduationYear: Number(e.target.value) })}
                className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-2 text-sm outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-600">CGPA</label>
              <input
                type="number"
                step="0.1"
                min="0"
                max="10"
                value={form.cgpa}
                onChange={(e) => setForm({ ...form, cgpa: Number(e.target.value) })}
                className="mt-1 w-full rounded-xl border border-slate-300 px-2.5 py-2 text-sm outline-none focus:border-indigo-500"
              />
            </div>
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600">Professional Bio</label>
          <textarea
            rows={3}
            value={form.bio}
            onChange={(e) => setForm({ ...form, bio: e.target.value })}
            className="mt-1 w-full rounded-xl border border-slate-300 p-3 text-sm outline-none focus:border-indigo-500"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600">Career Goals</label>
          <textarea
            rows={2}
            value={form.careerGoals}
            onChange={(e) => setForm({ ...form, careerGoals: e.target.value })}
            className="mt-1 w-full rounded-xl border border-slate-300 p-3 text-sm outline-none focus:border-indigo-500"
          />
        </div>

        <div className="flex items-center justify-between pt-2">
          {savedMsg ? (
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-600">
              <CheckCircle2 className="h-4 w-4" /> {savedMsg}
            </span>
          ) : (
            <span />
          )}
          <button
            type="submit"
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
          >
            <Save className="h-4 w-4" />
            Save Changes
          </button>
        </div>
      </form>
    </div>
  );
}
