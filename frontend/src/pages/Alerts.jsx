import React, { useState, useMemo } from 'react';
import {
  AlertTriangle, Search, ChevronDown, ChevronUp, Shield,
  MapPin, Activity, Eye, Clock, X
} from 'lucide-react';

export default function Alerts({ analysisData }) {
  const [search, setSearch] = useState('');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [expandedId, setExpandedId] = useState(null);
  const [viewMode, setViewMode] = useState('cards'); // 'cards' or 'table'

  const humanAlerts = analysisData?.human_alerts || [];
  const legacyAlerts = analysisData?.alerts || [];

  const filtered = useMemo(() => {
    let result = [...humanAlerts];
    if (search) {
      const s = search.toLowerCase();
      result = result.filter(a =>
        a.user_id?.toLowerCase().includes(s) ||
        a.ip_address?.includes(s) ||
        a.title?.toLowerCase().includes(s) ||
        a.description?.toLowerCase().includes(s)
      );
    }
    if (severityFilter !== 'all') {
      result = result.filter(a => a.severity === severityFilter);
    }
    result.sort((a, b) => (b.risk_score || 0) - (a.risk_score || 0));
    return result;
  }, [humanAlerts, search, severityFilter]);

  if (!analysisData) return (
    <div className="flex items-center justify-center h-[60vh]">
      <div className="text-center">
        <AlertTriangle className="w-12 h-12 text-slate-700 mx-auto mb-4" />
        <p className="text-lg font-semibold text-slate-400">No Alerts</p>
        <p className="text-sm text-slate-600 mt-2">Run analysis to generate intelligence alerts.</p>
      </div>
    </div>
  );

  const sevCounts = { critical: 0, high: 0, medium: 0, low: 0 };
  humanAlerts.forEach(a => { if (sevCounts[a.severity] !== undefined) sevCounts[a.severity]++; });

  const sevColors = {
    critical: { dot: '#ef4444', bg: 'rgba(239, 68, 68, 0.08)', border: 'rgba(239, 68, 68, 0.15)' },
    high: { dot: '#f59e0b', bg: 'rgba(245, 158, 11, 0.08)', border: 'rgba(245, 158, 11, 0.15)' },
    medium: { dot: '#3b82f6', bg: 'rgba(59, 130, 246, 0.08)', border: 'rgba(59, 130, 246, 0.15)' },
    low: { dot: '#10b981', bg: 'rgba(16, 185, 129, 0.08)', border: 'rgba(16, 185, 129, 0.15)' },
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* ── Header ──────────────────────────────────────────── */}
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <span className="pulse-dot red" />
            Intelligence Alerts
          </h2>
          <p className="text-sm text-slate-500 mt-1">{humanAlerts.length} intelligence alerts • {legacyAlerts.length} raw alerts</p>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          {Object.entries(sevCounts).map(([sev, count]) => (
            <button key={sev} onClick={() => setSeverityFilter(sev === severityFilter ? 'all' : sev)} className={`glow-badge ${sev} cursor-pointer ${severityFilter === sev ? 'ring-1 ring-white/20' : ''}`}>
              {sev}: {count}
            </button>
          ))}
        </div>
      </div>

      {/* ── Filters ────────────────────────────────────────── */}
      <div className="glass-card p-4 flex items-center gap-4 flex-wrap">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600" />
          <input type="text" value={search} onChange={e => setSearch(e.target.value)} placeholder="Search alerts by user, IP, or description..." className="w-full h-10 pl-10 pr-4 rounded-xl bg-white/[0.04] border border-white/[0.06] text-sm text-slate-300 placeholder:text-slate-600 focus:outline-none focus:border-cyan-500/30 transition-all" id="alert-search" />
        </div>
        <select value={severityFilter} onChange={e => setSeverityFilter(e.target.value)} className="h-10 px-4 rounded-xl bg-white/[0.04] border border-white/[0.06] text-sm text-slate-300 focus:outline-none appearance-none cursor-pointer" id="severity-filter">
          <option value="all">All Severity</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <div className="flex items-center gap-1 p-1 rounded-xl bg-white/[0.04] border border-white/[0.06]">
          <button
            onClick={() => setViewMode('cards')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${viewMode === 'cards' ? 'bg-cyan-500/20 text-cyan-300' : 'text-slate-500 hover:text-slate-300'}`}
          >
            Cards
          </button>
          <button
            onClick={() => setViewMode('table')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${viewMode === 'table' ? 'bg-cyan-500/20 text-cyan-300' : 'text-slate-500 hover:text-slate-300'}`}
          >
            Table
          </button>
        </div>
      </div>

      {/* ── Alert Cards View ───────────────────────────────── */}
      {viewMode === 'cards' && (
        <div className="space-y-4">
          {filtered.length === 0 && (
            <div className="text-center py-12 text-slate-600">No alerts match your filters.</div>
          )}
          {filtered.map((alert, i) => {
            const sc = sevColors[alert.severity] || sevColors.low;
            const isExpanded = expandedId === alert.id;

            return (
              <div key={alert.id || i} className="glass-card overflow-hidden" style={{ animationDelay: `${i * 30}ms` }}>
                <div className="h-0.5" style={{ background: sc.dot }} />
                <div className="p-5">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-start gap-3 flex-1">
                      <div className="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0" style={{ background: sc.bg, border: `1px solid ${sc.border}` }}>
                        <AlertTriangle className="w-5 h-5" style={{ color: sc.dot }} />
                      </div>
                      <div className="flex-1 min-w-0">
                        <h3 className="text-sm font-semibold text-white">{alert.title}</h3>
                        <p className="text-xs text-slate-400 mt-1 leading-relaxed">{alert.description}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 ml-3 flex-shrink-0">
                      <span className={`glow-badge ${alert.severity}`}>{alert.severity}</span>
                      <span className={`text-sm font-bold ${alert.risk_score > 70 ? 'text-red-400' : alert.risk_score > 40 ? 'text-amber-400' : 'text-emerald-400'}`}>
                        {alert.risk_score?.toFixed(1)}%
                      </span>
                    </div>
                  </div>

                  {/* Quick info row */}
                  <div className="flex items-center gap-4 flex-wrap text-[11px] text-slate-500 mb-3">
                    <span className="flex items-center gap-1">
                      <Shield className="w-3 h-3" />
                      <span className="text-cyan-400 font-mono">{alert.user_id}</span>
                    </span>
                    <span className="flex items-center gap-1">
                      <Activity className="w-3 h-3" />
                      {alert.activity_type?.replace(/_/g, ' ')}
                    </span>
                    {alert.crime_type && alert.crime_type !== 'none' && (
                      <span className="px-2 py-0.5 rounded bg-red-500/10 border border-red-500/15 text-red-300 text-[10px]">
                        {alert.crime_type}
                      </span>
                    )}
                    <span className="flex items-center gap-1">
                      <Clock className="w-3 h-3" />
                      {alert.timestamp ? new Date(alert.timestamp).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '-'}
                    </span>
                    {alert.locations?.length > 0 && (
                      <span className="flex items-center gap-1">
                        <MapPin className="w-3 h-3" />
                        {alert.locations.slice(0, 2).join(', ')}
                      </span>
                    )}
                  </div>

                  {/* Actions */}
                  <button
                    onClick={() => setExpandedId(isExpanded ? null : alert.id)}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-medium text-cyan-400 bg-cyan-500/10 border border-cyan-500/20 hover:bg-cyan-500/15 transition-all cursor-pointer"
                  >
                    {isExpanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                    {isExpanded ? 'Hide' : 'Why is this flagged?'}
                  </button>

                  {/* Expanded — Explanations */}
                  {isExpanded && alert.explanations && (
                    <div className="mt-4 pt-4 border-t border-white/[0.04] animate-fade-in">
                      <p className="text-[10px] text-slate-500 uppercase tracking-wider mb-2">Investigation Reasons</p>
                      <div className="space-y-2">
                        {alert.explanations.map((exp, ei) => (
                          <div key={ei} className="flex items-start gap-2 p-3 rounded-lg" style={{ background: sc.bg, border: `1px solid ${sc.border}` }}>
                            <Eye className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" style={{ color: sc.dot }} />
                            <p className="text-xs text-slate-300 leading-relaxed">{exp}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* ── Table View (Legacy) ─────────────────────────────── */}
      {viewMode === 'table' && (
        <div className="glass-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Severity</th>
                  <th>Timestamp</th>
                  <th>User ID</th>
                  <th>IP Address</th>
                  <th>Activity</th>
                  <th>Status</th>
                  <th>Risk Score</th>
                  <th>Anomaly</th>
                </tr>
              </thead>
              <tbody>
                {legacyAlerts.length === 0 && (
                  <tr><td colSpan={8} className="text-center py-8 text-slate-600">No raw alerts available.</td></tr>
                )}
                {legacyAlerts.map((a, i) => (
                  <tr key={i}>
                    <td><span className={`glow-badge ${a.severity}`}>{a.severity}</span></td>
                    <td className="text-slate-400 text-xs font-mono">{a.timestamp ? new Date(a.timestamp).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '-'}</td>
                    <td className="font-mono text-cyan-300 text-xs">{a.user_id}</td>
                    <td className="font-mono text-blue-300 text-xs">{a.ip_address}</td>
                    <td><span className="px-2.5 py-1 rounded-md bg-white/[0.04] border border-white/[0.06] text-xs text-slate-300">{a.activity_type}</span></td>
                    <td className={`text-xs font-medium ${a.status === 'SUCCESS' ? 'text-emerald-400' : a.status === 'FAILED' ? 'text-red-400' : 'text-amber-400'}`}>{a.status}</td>
                    <td><span className={`text-sm font-bold ${a.risk_score > 70 ? 'text-red-400' : a.risk_score > 40 ? 'text-amber-400' : 'text-emerald-400'}`}>{a.risk_score?.toFixed(1)}%</span></td>
                    <td>{a.anomaly_flag ? <span className="glow-badge critical">YES</span> : <span className="text-slate-600 text-xs">No</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
