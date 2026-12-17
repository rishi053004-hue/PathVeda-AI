import React, { useEffect, useState } from 'react';
import { BookOpen, ExternalLink, Search, Star } from 'lucide-react';
import api from '../services/api';

export default function CoursesCatalogPage() {
  const [resources, setResources] = useState([]);
  const [search, setSearch] = useState('');
  const [level, setLevel] = useState('All');

  useEffect(() => {
    api.get('/resources', { params: { search: search || undefined, level } }).then(({ data }) => {
      setResources(data.resources || []);
    });
  }, [search, level]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Curated Course & Learning Library</h2>
          <p className="text-sm text-slate-500">
            Verified documentation, free certifications, and hands-on courses mapped to industry skills.
          </p>
        </div>

        <div className="flex flex-wrap gap-2.5">
          <div className="relative">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filter by skill or title..."
              className="rounded-xl border border-slate-300 bg-white py-2 pl-9 pr-3 text-xs outline-none focus:border-indigo-500"
            />
          </div>
          <select
            value={level}
            onChange={(e) => setLevel(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-semibold outline-none focus:border-indigo-500"
          >
            <option value="All">All Levels</option>
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Advanced">Advanced</option>
          </select>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {resources.map((res) => (
          <a
            key={res._id}
            href={res.url}
            target="_blank"
            rel="noreferrer"
            className="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-indigo-300 hover:shadow-md"
          >
            <div>
              <div className="flex items-center justify-between text-[11px]">
                <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 font-bold text-indigo-700">
                  {res.skillName}
                </span>
                <span className="inline-flex items-center gap-1 font-semibold text-amber-600">
                  <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                  {res.rating}
                </span>
              </div>
              <h3 className="mt-3 text-sm font-bold text-slate-900 group-hover:text-indigo-600">
                {res.title}
              </h3>
              <p className="mt-1 text-xs text-slate-500">{res.provider}</p>
            </div>
            <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
              <span className="font-semibold text-emerald-700">
                {res.isFree ? 'Free' : 'Paid'} • {res.level} • {res.durationHours}h
              </span>
              <span className="inline-flex items-center gap-1 font-semibold text-indigo-600">
                Open <ExternalLink className="h-3.5 w-3.5" />
              </span>
            </div>
          </a>
        ))}
      </div>
    </div>
  );
}
