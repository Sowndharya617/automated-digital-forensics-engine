import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, BarChart3, GitBranch, AlertTriangle,
  Shield, LogOut, Upload, Database, Activity, UserCog
} from 'lucide-react';

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/profiles', label: 'Profiles', icon: UserCog },
  { path: '/analytics', label: 'Analytics', icon: BarChart3 },
  { path: '/correlation', label: 'Correlation', icon: GitBranch },
  { path: '/alerts', label: 'Alerts', icon: AlertTriangle },
];

export default function Sidebar({ user, onLogout }) {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <aside className="fixed left-0 top-0 h-screen w-[260px] flex flex-col border-r border-white/[0.06] z-50"
      style={{
        background: 'linear-gradient(180deg, rgba(10, 15, 30, 0.95), rgba(6, 10, 20, 0.98))',
        backdropFilter: 'blur(20px)',
      }}
    >
      {/* ── Logo ─────────────────────────────────────────────── */}
      <div className="px-6 py-6 border-b border-white/[0.06]">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl flex items-center justify-center"
            style={{ background: 'linear-gradient(135deg, #06b6d4, #3b82f6)' }}
          >
            <Shield className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-bold text-white tracking-tight">ForensicAI</h1>
            <p className="text-[10px] text-slate-500 font-medium tracking-wider uppercase">Crime Intelligence</p>
          </div>
        </div>
      </div>

      {/* ── System Status ────────────────────────────────────── */}
      <div className="px-5 py-4">
        <div className="flex items-center gap-2 px-3 py-2 rounded-lg" style={{ background: 'rgba(16, 185, 129, 0.08)' }}>
          <div className="pulse-dot green" />
          <span className="text-[11px] font-medium text-emerald-400 ml-1">Engine Online</span>
        </div>
      </div>

      {/* ── Navigation ───────────────────────────────────────── */}
      <nav className="flex-1 px-4 py-2 space-y-1">
        <p className="text-[10px] font-bold text-slate-600 uppercase tracking-[0.2em] px-4 mb-3">Investigation</p>
        {navItems.map(item => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <button
              key={item.path}
              onClick={() => navigate(item.path)}
              className={`nav-item w-full ${isActive ? 'active' : ''}`}
              id={`nav-${item.label.toLowerCase()}`}
            >
              <Icon className="w-[18px] h-[18px]" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      {/* ── Quick Actions ────────────────────────────────────── */}
      <div className="px-4 py-3 border-t border-white/[0.06]">
        <p className="text-[10px] font-bold text-slate-600 uppercase tracking-[0.2em] px-4 mb-3">Data</p>
        <button
          onClick={() => navigate('/dashboard')}
          className="nav-item w-full text-cyan-400/70 hover:text-cyan-300"
        >
          <Database className="w-[18px] h-[18px]" />
          <span>Data Hub</span>
        </button>
      </div>

      {/* ── User Profile ─────────────────────────────────────── */}
      <div className="p-4 border-t border-white/[0.06]">
        <div className="flex items-center gap-3 px-2">
          <div className="w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold text-cyan-300"
            style={{ background: 'linear-gradient(135deg, rgba(6, 182, 212, 0.15), rgba(59, 130, 246, 0.15))' }}
          >
            {user?.name?.[0] || 'A'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-xs font-semibold text-slate-200 truncate">{user?.name || 'Admin'}</p>
            <p className="text-[10px] text-slate-500">{user?.role || 'Analyst'}</p>
          </div>
          <button
            onClick={onLogout}
            className="p-2 rounded-lg text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-all"
            id="btn-logout"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </aside>
  );
}
