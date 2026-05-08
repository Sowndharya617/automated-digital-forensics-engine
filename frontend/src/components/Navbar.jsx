import React from 'react';
import { Bell, Search, Shield, ChevronDown } from 'lucide-react';

export default function Navbar({ title, alertCount = 0 }) {
  return (
    <header className="sticky top-0 z-40 flex items-center justify-between h-16 px-8 border-b border-white/[0.06]"
      style={{
        background: 'rgba(6, 10, 20, 0.8)',
        backdropFilter: 'blur(16px)',
      }}
    >
      {/* ── Title ────────────────────────────────────────────── */}
      <div className="flex items-center gap-3">
        <h2 className="text-lg font-semibold text-white tracking-tight">{title}</h2>
      </div>

      {/* ── Right Section ────────────────────────────────────── */}
      <div className="flex items-center gap-3">
        {/* Search */}
        <div className="relative group">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 group-focus-within:text-cyan-400 transition-colors" />
          <input
            type="text"
            placeholder="Search threats..."
            className="w-56 h-9 pl-10 pr-4 rounded-xl bg-white/[0.04] border border-white/[0.06] text-sm text-slate-300 placeholder:text-slate-600 focus:outline-none focus:border-cyan-500/30 focus:bg-white/[0.06] transition-all"
            id="search-input"
          />
        </div>

        {/* Notifications */}
        <button className="relative p-2.5 rounded-xl text-slate-400 hover:text-white hover:bg-white/[0.06] transition-all" id="btn-notifications">
          <Bell className="w-[18px] h-[18px]" />
          {alertCount > 0 && (
            <span className="absolute -top-0.5 -right-0.5 w-4.5 h-4.5 flex items-center justify-center text-[9px] font-bold text-white rounded-full"
              style={{
                background: 'linear-gradient(135deg, #ef4444, #dc2626)',
                minWidth: '18px',
                height: '18px',
                boxShadow: '0 0 8px rgba(239, 68, 68, 0.4)',
              }}
            >
              {alertCount > 9 ? '9+' : alertCount}
            </span>
          )}
        </button>

        {/* Threat Level Indicator */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl border border-white/[0.06]"
          style={{ background: 'rgba(255, 255, 255, 0.02)' }}
        >
          <Shield className="w-3.5 h-3.5 text-cyan-400" />
          <span className="text-[11px] font-semibold text-slate-400">v2.0</span>
        </div>
      </div>
    </header>
  );
}
