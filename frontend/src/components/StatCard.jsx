import React from 'react';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function StatCard({ icon: Icon, label, value, trend, trendValue, color = 'cyan', delay = 0 }) {
  const colorMap = {
    cyan: { gradient: 'from-cyan-500/20 to-blue-500/20', text: 'text-cyan-400', glow: 'rgba(6,182,212,0.15)' },
    red: { gradient: 'from-red-500/20 to-pink-500/20', text: 'text-red-400', glow: 'rgba(239,68,68,0.15)' },
    amber: { gradient: 'from-amber-500/20 to-orange-500/20', text: 'text-amber-400', glow: 'rgba(245,158,11,0.15)' },
    green: { gradient: 'from-emerald-500/20 to-teal-500/20', text: 'text-emerald-400', glow: 'rgba(16,185,129,0.15)' },
    purple: { gradient: 'from-purple-500/20 to-indigo-500/20', text: 'text-purple-400', glow: 'rgba(139,92,246,0.15)' },
  };

  const c = colorMap[color] || colorMap.cyan;

  return (
    <div
      className="stat-card animate-slide-up group"
      style={{ animationDelay: `${delay}ms` }}
    >
      {/* Background glow */}
      <div className="absolute -top-20 -right-20 w-40 h-40 rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-500"
        style={{ background: `radial-gradient(circle, ${c.glow}, transparent 70%)` }}
      />

      <div className="relative flex items-start justify-between">
        <div>
          <p className="stat-label">{label}</p>
          <p className="stat-value mt-1">{typeof value === 'number' ? value.toLocaleString() : String(value)}</p>
          {trendValue !== undefined && (
            <div className="flex items-center gap-1 mt-3">
              {trend === 'up' && <TrendingUp className="w-3.5 h-3.5 text-emerald-400" />}
              {trend === 'down' && <TrendingDown className="w-3.5 h-3.5 text-red-400" />}
              {trend === 'neutral' && <Minus className="w-3.5 h-3.5 text-slate-500" />}
              <span className={`text-xs font-medium ${
                trend === 'up' ? 'text-emerald-400' : trend === 'down' ? 'text-red-400' : 'text-slate-500'
              }`}>
                {trendValue}
              </span>
            </div>
          )}
        </div>
        <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${c.gradient} flex items-center justify-center`}>
          <Icon className={`w-5 h-5 ${c.text}`} />
        </div>
      </div>
    </div>
  );
}
