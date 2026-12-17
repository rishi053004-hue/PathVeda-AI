import React, { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  ClipboardCheck,
  Sparkles,
  GitBranch,
  FileText,
  Scale,
  Bot,
  BookOpen,
  UserCircle,
  ShieldCheck,
  LogOut,
  Menu,
  X,
  GraduationCap,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true },
  { to: '/assessment', label: 'Skill Assessment & Quiz', icon: ClipboardCheck },
  { to: '/recommendations', label: 'AI Predictions', icon: Sparkles },
  { to: '/roadmap', label: 'Skill Gap & Roadmap', icon: GitBranch },
  { to: '/resume', label: 'Resume ATS Analyzer', icon: FileText },
  { to: '/compare', label: 'Compare Roles', icon: Scale },
  { to: '/mentor', label: 'AI Career Mentor', icon: Bot },
  { to: '/courses', label: 'Course Library', icon: BookOpen },
  { to: '/profile', label: 'Student Profile', icon: UserCircle },
];

export default function Layout() {
  const { user, profile, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/auth');
  };

  const navItems = user?.role === 'admin'
    ? [...NAV_ITEMS, { to: '/admin', label: 'Admin Console', icon: ShieldCheck }]
    : NAV_ITEMS;

  const sidebarContent = (
    <div className="flex h-full flex-col bg-slate-950 text-slate-200">
      <div className="flex items-center gap-3 border-b border-slate-800 px-5 py-5">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white shadow-lg shadow-indigo-500/30">
          <GraduationCap className="h-5 w-5" />
        </div>
        <div>
          <h1 className="text-base font-bold tracking-tight text-white">PathVeda AI</h1>
          <p className="text-[11px] font-medium text-indigo-300">Python ML + React</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/25'
                    : 'text-slate-400 hover:bg-slate-900 hover:text-slate-100'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="border-t border-slate-800 p-4">
        <div className="mb-3 flex items-center gap-3 rounded-xl bg-slate-900/80 p-2.5">
          <div
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-sm font-bold text-white"
            style={{ backgroundColor: user?.avatarColor || '#6366f1' }}
          >
            {(user?.fullName || 'S').charAt(0).toUpperCase()}
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-semibold text-white">{user?.fullName}</p>
            <p className="truncate text-xs text-slate-400 capitalize">
              {user?.role} {profile?.branch ? `• ${profile.branch.split('-')[0].trim()}` : ''}
            </p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-slate-800 bg-slate-900 px-3 py-2 text-xs font-semibold text-slate-300 transition hover:border-rose-500/40 hover:bg-rose-500/10 hover:text-rose-300"
        >
          <LogOut className="h-3.5 w-3.5" />
          Sign Out
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-screen bg-slate-50">
      {/* Desktop Sidebar */}
      <aside className="hidden w-64 shrink-0 lg:block">{sidebarContent}</aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm" onClick={() => setMobileOpen(false)} />
          <div className="relative z-10 w-64">{sidebarContent}</div>
          <button
            onClick={() => setMobileOpen(false)}
            className="relative z-10 m-3 flex h-9 w-9 items-center justify-center rounded-full bg-white text-slate-900 shadow"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
      )}

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-slate-200 bg-white/90 px-4 py-3 backdrop-blur-md sm:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
                PathVeda AI — Career Guidance &amp; Recommendation System
              </p>
              <p className="text-xs text-slate-500 hidden sm:block">
                {profile?.college || 'Lakshmi Narain College of Technology, Bhopal'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            {profile?.targetRole?.title && (
              <span className="hidden rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 md:inline-flex items-center gap-1.5">
                <Sparkles className="h-3.5 w-3.5" />
                Target: {profile.targetRole.title}
              </span>
            )}
            <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
              {profile?.skills?.length || 0} Skills Tracked
            </span>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <div className="mx-auto max-w-7xl">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
