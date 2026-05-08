import React, { useState, useMemo } from 'react';
import {
  UserCog, Shield, MapPin, Clock, Fingerprint, AlertTriangle,
  ChevronDown, ChevronUp, Search, Monitor, Globe, Activity, X
} from 'lucide-react';

export default function Profiles({ analysisData }) {
  const [search, setSearch] = useState('');
  const [riskFilter, setRiskFilter] = useState('all');
  const [expandedId, setExpandedId] = useState(null);
  const [selectedProfile, setSelectedProfile] = useState(null);

  const profiles = analysisData?.profiles || [];

  const filtered = useMemo(() => {
    let result = [...profiles];
    if (search) {
      const s = search.toLowerCase();
      result = result.filter(p =>
        p.user_id?.toLowerCase().includes(s) ||
        p.alias_name?.toLowerCase().includes(s) ||
        p.behavior_pattern?.toLowerCase().includes(s) ||
        p.geolocation?.toLowerCase().includes(s)
      );
    }
    if (riskFilter !== 'all') {
      result = result.filter(p => p.risk_level === riskFilter);
    }
    return result;
  }, [profiles, search, riskFilter]);

  if (!analysisData) return (
    <div className="flex items-center justify-center h-[60vh]">
      <div className="text-center">
        <UserCog className="w-12 h-12 text-slate-700 mx-auto mb-4" />
        <p className="text-lg font-semibold text-slate-400">No Profiles Available</p>
        <p className="text-sm text-slate-600 mt-2">Run analysis from Dashboard to generate criminal profiles.</p>
      </div>
    </div>
  );

  const riskCounts = { High: 0, Medium: 0, Low: 0 };
  profiles.forEach(p => { if (riskCounts[p.risk_level] !== undefined) riskCounts[p.risk_level]++; });

  const riskColorMap = {
    High: { bg: 'rgba(239, 68, 68, 0.1)', border: 'rgba(239, 68, 68, 0.2)', text: 'text-red-400', badge: 'critical', dot: '#ef4444' },
    Medium: { bg: 'rgba(245, 158, 11, 0.1)', border: 'rgba(245, 158, 11, 0.2)', text: 'text-amber-400', badge: 'high', dot: '#f59e0b' },
    Low: { bg: 'rgba(16, 185, 129, 0.1)', border: 'rgba(16, 185, 129, 0.2)', text: 'text-emerald-400', badge: 'low', dot: '#10b981' },
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* ── Header ────────────────────────────────────────────── */}
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Fingerprint className="w-5 h-5 text-cyan-400" />
            Criminal Profiles
          </h2>
          <p className="text-sm text-slate-500 mt-1">{profiles.length} profiles generated • {riskCounts.High} high-risk individuals</p>
        </div>
        <div className="flex items-center gap-2 flex-wrap">
          {Object.entries(riskCounts).map(([level, count]) => (
            <button
              key={level}
              onClick={() => setRiskFilter(level === riskFilter ? 'all' : level)}
              className={`glow-badge ${riskColorMap[level].badge} cursor-pointer ${riskFilter === level ? 'ring-1 ring-white/20' : ''}`}
            >
              {level}: {count}
            </button>
          ))}
        </div>
      </div>

      {/* ── Search ────────────────────────────────────────────── */}
      <div className="glass-card p-4 flex items-center gap-4 flex-wrap">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600" />
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search by name, user ID, behavior, or location..."
            className="w-full h-10 pl-10 pr-4 rounded-xl bg-white/[0.04] border border-white/[0.06] text-sm text-slate-300 placeholder:text-slate-600 focus:outline-none focus:border-cyan-500/30 transition-all"
            id="profile-search"
          />
        </div>
        <select
          value={riskFilter}
          onChange={e => setRiskFilter(e.target.value)}
          className="h-10 px-4 rounded-xl bg-white/[0.04] border border-white/[0.06] text-sm text-slate-300 focus:outline-none appearance-none cursor-pointer"
          id="risk-filter"
        >
          <option value="all">All Risk Levels</option>
          <option value="High">High Risk</option>
          <option value="Medium">Medium Risk</option>
          <option value="Low">Low Risk</option>
        </select>
      </div>

      {/* ── Summary Stats ─────────────────────────────────────── */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-5 text-center">
          <UserCog className="w-5 h-5 text-cyan-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-white">{profiles.length}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Total Profiles</p>
        </div>
        <div className="glass-card p-5 text-center">
          <AlertTriangle className="w-5 h-5 text-red-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-red-400">{riskCounts.High}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">High Risk</p>
        </div>
        <div className="glass-card p-5 text-center">
          <Shield className="w-5 h-5 text-amber-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-amber-400">{riskCounts.Medium}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Medium Risk</p>
        </div>
        <div className="glass-card p-5 text-center">
          <Activity className="w-5 h-5 text-emerald-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-emerald-400">{riskCounts.Low}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Low Risk</p>
        </div>
      </div>

      {/* ── Profile Cards ─────────────────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {filtered.length === 0 && (
          <div className="col-span-2 text-center py-12 text-slate-600">
            No profiles match your filters.
          </div>
        )}
        {filtered.map((p, i) => {
          const rc = riskColorMap[p.risk_level] || riskColorMap.Low;
          const isExpanded = expandedId === p.user_id;

          return (
            <div
              key={p.user_id}
              className="glass-card overflow-hidden transition-all duration-300"
              style={{ animationDelay: `${i * 50}ms` }}
            >
              {/* Risk indicator bar */}
              <div className="h-1" style={{ background: rc.dot }} />

              <div className="p-6">
                {/* ── Header ────────────────────────────────── */}
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div
                      className="w-12 h-12 rounded-xl flex items-center justify-center text-lg font-bold"
                      style={{ background: rc.bg, border: `1px solid ${rc.border}`, color: rc.dot }}
                    >
                      {p.alias_name?.charAt(0) || '?'}
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-white">{p.alias_name}</h3>
                      <p className="text-xs text-slate-500 font-mono">{p.user_id} • {p.profile_id}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`glow-badge ${rc.badge}`}>{p.risk_level}</span>
                  </div>
                </div>

                {/* ── Key Metrics ───────────────────────────── */}
                <div className="grid grid-cols-3 gap-3 mb-4">
                  <div className="p-3 rounded-lg bg-white/[0.02] border border-white/[0.04] text-center">
                    <p className={`text-lg font-bold ${rc.text}`}>{p.anomaly_score?.toFixed(1)}%</p>
                    <p className="text-[9px] text-slate-500 uppercase tracking-wider">Risk Score</p>
                  </div>
                  <div className="p-3 rounded-lg bg-white/[0.02] border border-white/[0.04] text-center">
                    <p className="text-lg font-bold text-white">{p.total_events}</p>
                    <p className="text-[9px] text-slate-500 uppercase tracking-wider">Events</p>
                  </div>
                  <div className="p-3 rounded-lg bg-white/[0.02] border border-white/[0.04] text-center">
                    <p className="text-lg font-bold text-blue-400">{p.unique_ips}</p>
                    <p className="text-[9px] text-slate-500 uppercase tracking-wider">IPs Used</p>
                  </div>
                </div>

                {/* ── Behavior & Location ───────────────────── */}
                <div className="space-y-2 mb-4">
                  <div className="flex items-start gap-2">
                    <Activity className="w-3.5 h-3.5 text-slate-500 mt-0.5 flex-shrink-0" />
                    <p className="text-xs text-slate-400">
                      <span className="text-slate-500">Pattern:</span>{' '}
                      <span className="text-slate-300">{p.behavior_pattern}</span>
                    </p>
                  </div>
                  <div className="flex items-start gap-2">
                    <MapPin className="w-3.5 h-3.5 text-slate-500 mt-0.5 flex-shrink-0" />
                    <p className="text-xs text-slate-400">
                      <span className="text-slate-500">Location:</span>{' '}
                      <span className="text-slate-300">
                        {p.location_detail?.city && p.location_detail.city !== 'Unknown'
                          ? `${p.location_detail.city}, ${p.location_detail.country}`
                          : p.geolocation}
                      </span>
                    </p>
                  </div>
                  <div className="flex items-start gap-2">
                    <Clock className="w-3.5 h-3.5 text-slate-500 mt-0.5 flex-shrink-0" />
                    <p className="text-xs text-slate-400">
                      <span className="text-slate-500">Last active:</span>{' '}
                      <span className="text-slate-300">
                        {p.last_activity_timestamp && p.last_activity_timestamp !== 'Unknown'
                          ? new Date(p.last_activity_timestamp).toLocaleString([], { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
                          : 'Unknown'}
                      </span>
                    </p>
                  </div>
                </div>

                {/* ── Linked Crimes ─────────────────────────── */}
                {p.linked_crimes && p.linked_crimes.length > 0 && (
                  <div className="mb-4">
                    <p className="text-[10px] text-slate-500 uppercase tracking-wider mb-2">Linked Crimes</p>
                    <div className="flex flex-wrap gap-1.5">
                      {p.linked_crimes.slice(0, 4).map((crime, ci) => (
                        <span key={ci} className="px-2 py-1 rounded-md text-[10px] font-medium text-red-300 bg-red-500/10 border border-red-500/20">
                          {crime}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* ── Actions ──────────────────────────────── */}
                <div className="flex items-center gap-2 pt-3 border-t border-white/[0.04]">
                  <button
                    onClick={() => setExpandedId(isExpanded ? null : p.user_id)}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-medium text-cyan-400 bg-cyan-500/10 border border-cyan-500/20 hover:bg-cyan-500/15 transition-all cursor-pointer"
                    id={`btn-details-${p.user_id}`}
                  >
                    {isExpanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                    {isExpanded ? 'Hide Details' : 'View Details'}
                  </button>
                  <button
                    onClick={() => setSelectedProfile(p)}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg text-[11px] font-medium text-purple-400 bg-purple-500/10 border border-purple-500/20 hover:bg-purple-500/15 transition-all cursor-pointer"
                  >
                    <Fingerprint className="w-3 h-3" />
                    Full Report
                  </button>
                </div>

                {/* ── Expanded Details ──────────────────────── */}
                {isExpanded && (
                  <div className="mt-4 pt-4 border-t border-white/[0.04] space-y-3 animate-fade-in">
                    {/* IP Addresses */}
                    {p.ip_addresses?.length > 0 && (
                      <div>
                        <p className="text-[10px] text-slate-500 uppercase tracking-wider mb-1.5">IP Addresses</p>
                        <div className="flex flex-wrap gap-1.5">
                          {p.ip_addresses.map((ip, ii) => (
                            <span key={ii} className="px-2 py-1 rounded-md text-[10px] font-mono text-blue-300 bg-blue-500/10 border border-blue-500/20">
                              {ip}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                    {/* Activity Summary */}
                    {p.activity_summary && Object.keys(p.activity_summary).length > 0 && (
                      <div>
                        <p className="text-[10px] text-slate-500 uppercase tracking-wider mb-1.5">Activity Breakdown</p>
                        <div className="space-y-1">
                          {Object.entries(p.activity_summary).slice(0, 5).map(([act, count]) => (
                            <div key={act} className="flex items-center gap-2">
                              <div className="flex-1 h-1.5 rounded-full bg-white/[0.04]">
                                <div
                                  className="h-full rounded-full"
                                  style={{
                                    width: `${Math.min((count / p.total_events) * 100, 100)}%`,
                                    background: ['DATA_EXFILTRATION', 'C2_COMMUNICATION', 'LATERAL_MOVEMENT', 'PRIVILEGE_ESCALATION'].includes(act) ? '#ef4444' : '#06b6d4',
                                  }}
                                />
                              </div>
                              <span className="text-[10px] text-slate-400 w-32 truncate">{act.replace(/_/g, ' ')}</span>
                              <span className="text-[10px] text-slate-500 w-8 text-right">{count}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                    {/* Device Info */}
                    {p.device_info?.devices_used > 0 && (
                      <div className="flex items-center gap-2">
                        <Monitor className="w-3.5 h-3.5 text-slate-500" />
                        <span className="text-xs text-slate-400">
                          {p.device_info.devices_used} device(s) • Primary: <span className="text-cyan-300 font-mono">{p.device_info.primary_device}</span>
                        </span>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* ── Full Report Modal ──────────────────────────────────── */}
      {selectedProfile && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4" onClick={() => setSelectedProfile(null)}>
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" />
          <div
            className="relative w-full max-w-2xl max-h-[80vh] overflow-y-auto glass-card p-8 animate-slide-up"
            onClick={e => e.stopPropagation()}
          >
            <button
              onClick={() => setSelectedProfile(null)}
              className="absolute top-4 right-4 p-2 rounded-lg text-slate-500 hover:text-white hover:bg-white/10 transition-all"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="flex items-center gap-4 mb-6">
              <div
                className="w-16 h-16 rounded-2xl flex items-center justify-center text-2xl font-bold"
                style={{
                  background: riskColorMap[selectedProfile.risk_level]?.bg,
                  border: `1px solid ${riskColorMap[selectedProfile.risk_level]?.border}`,
                  color: riskColorMap[selectedProfile.risk_level]?.dot,
                }}
              >
                {selectedProfile.alias_name?.charAt(0)}
              </div>
              <div>
                <h2 className="text-xl font-bold text-white">{selectedProfile.alias_name}</h2>
                <p className="text-sm text-slate-500 font-mono">{selectedProfile.user_id} • {selectedProfile.profile_id}</p>
                <span className={`glow-badge ${riskColorMap[selectedProfile.risk_level]?.badge} mt-1`}>
                  {selectedProfile.risk_level} Risk — Score: {selectedProfile.anomaly_score?.toFixed(1)}%
                </span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-6">
              <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <p className="text-[10px] text-slate-500 uppercase tracking-wider">Total Events</p>
                <p className="text-2xl font-bold text-white mt-1">{selectedProfile.total_events}</p>
              </div>
              <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <p className="text-[10px] text-slate-500 uppercase tracking-wider">Anomalies</p>
                <p className="text-2xl font-bold text-red-400 mt-1">{selectedProfile.anomaly_count}</p>
              </div>
              <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <p className="text-[10px] text-slate-500 uppercase tracking-wider">IPs Used</p>
                <p className="text-2xl font-bold text-blue-400 mt-1">{selectedProfile.unique_ips}</p>
              </div>
              <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <p className="text-[10px] text-slate-500 uppercase tracking-wider">Location</p>
                <p className="text-lg font-bold text-white mt-1">
                  {selectedProfile.location_detail?.city !== 'Unknown' ? selectedProfile.location_detail?.city : selectedProfile.geolocation}
                </p>
              </div>
            </div>

            <div className="space-y-4">
              <div>
                <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Behavior Pattern</p>
                <p className="text-sm text-slate-300 leading-relaxed">{selectedProfile.behavior_pattern}</p>
              </div>

              {selectedProfile.linked_crimes?.length > 0 && (
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Linked Crimes</p>
                  <div className="flex flex-wrap gap-2">
                    {selectedProfile.linked_crimes.map((crime, i) => (
                      <span key={i} className="px-3 py-1.5 rounded-lg text-xs font-medium text-red-300 bg-red-500/10 border border-red-500/20">
                        {crime}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {selectedProfile.ip_addresses?.length > 0 && (
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Known IP Addresses</p>
                  <div className="flex flex-wrap gap-2">
                    {selectedProfile.ip_addresses.map((ip, i) => (
                      <span key={i} className="px-3 py-1.5 rounded-lg text-xs font-mono text-blue-300 bg-blue-500/10 border border-blue-500/20">
                        {ip}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div>
                <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Last Activity</p>
                <p className="text-sm text-slate-300">
                  {selectedProfile.last_activity_timestamp && selectedProfile.last_activity_timestamp !== 'Unknown'
                    ? new Date(selectedProfile.last_activity_timestamp).toLocaleString()
                    : 'Unknown'}
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
