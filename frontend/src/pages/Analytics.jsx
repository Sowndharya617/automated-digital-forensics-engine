import React from 'react';
import { AreaChart, Area, LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';

const COLORS = ['#06b6d4', '#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981', '#ef4444'];

export default function Analytics({ analysisData }) {
  const d = analysisData;
  if (!d) return (
    <div className="flex items-center justify-center h-[60vh]">
      <div className="text-center">
        <p className="text-lg font-semibold text-slate-400">No Data Available</p>
        <p className="text-sm text-slate-600 mt-2">Run an analysis from the Dashboard first.</p>
      </div>
    </div>
  );

  const hourly = d.temporal_analysis?.hourly_distribution?.map(h => ({ hour: `${h.hour}:00`, events: h.total, anomalies: h.anomalies })) || [];
  const daily = d.temporal_analysis?.daily_timeline?.map(t => ({ date: t.date?.slice(5), events: t.total, anomalies: t.anomalies, risk: Math.round(t.avg_risk || t.risk_avg || 0) })) || [];
  const attacks = d.attack_distribution?.map(a => ({ name: a.activity_type?.replace(/_/g, ' '), count: a.count, risk: a.avg_risk })) || [];
  const users = d.user_profiles?.slice(0, 10) || [];
  const clusters = d.model_results?.clustering?.clusters || [];

  // Radar data for top users
  const radarData = users.slice(0, 5).map(u => ({
    user: u.user_id,
    risk: u.avg_risk,
    events: Math.min(u.total_events / 10, 100),
    ips: u.unique_ips * 10,
    anomalies: u.anomaly_count * 10,
  }));

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Advanced Analytics</h2>
          <p className="text-sm text-slate-500 mt-1">{d.total_analyzed?.toLocaleString()} events analyzed • CCS: {(d.correlation_score * 100).toFixed(1)}%</p>
        </div>
      </div>

      {/* ── Row 1: Hourly + Risk Trend ─────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Hourly Activity Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={hourly}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="hour" tick={{ fontSize: 9, fill: '#64748b' }} interval={2} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
              <Tooltip contentStyle={{ background: 'rgba(10,15,30,0.95)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '12px', fontSize: '12px' }} />
              <Bar dataKey="events" fill="#06b6d4" fillOpacity={0.7} radius={[4, 4, 0, 0]} />
              <Bar dataKey="anomalies" fill="#ef4444" fillOpacity={0.8} radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Risk Score Trend</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={daily}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="date" tick={{ fontSize: 9, fill: '#64748b' }} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
              <Tooltip contentStyle={{ background: 'rgba(10,15,30,0.95)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '12px', fontSize: '12px' }} />
              <Line type="monotone" dataKey="risk" stroke="#f59e0b" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="anomalies" stroke="#ef4444" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* ── Row 2: Attack Types + Clusters ─────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Attack Type Analysis</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={attacks} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis type="number" tick={{ fontSize: 10, fill: '#64748b' }} />
              <YAxis dataKey="name" type="category" tick={{ fontSize: 9, fill: '#94a3b8' }} width={100} />
              <Tooltip contentStyle={{ background: 'rgba(10,15,30,0.95)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '12px', fontSize: '12px' }} />
              <Bar dataKey="count" radius={[0, 6, 6, 0]}>
                {attacks.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} fillOpacity={0.8} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">DBSCAN Threat Clusters</h3>
          <div className="space-y-3 max-h-[280px] overflow-y-auto pr-2">
            {clusters.length === 0 && <p className="text-sm text-slate-500">No clusters detected.</p>}
            {clusters.map((c, i) => (
              <div key={i} className="flex items-center gap-4 p-3 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <div className="w-10 h-10 rounded-lg flex items-center justify-center text-sm font-bold" style={{ background: `${COLORS[i % COLORS.length]}20`, color: COLORS[i % COLORS.length] }}>
                  C{c.cluster_id}
                </div>
                <div className="flex-1">
                  <p className="text-xs text-slate-300 font-medium">{c.size} events • {c.unique_ips || '?'} IPs</p>
                  <div className="w-full h-1.5 rounded-full bg-white/[0.04] mt-1.5">
                    <div className="h-full rounded-full" style={{ width: `${Math.min((c.avg_risk || 0), 100)}%`, background: (c.avg_risk || 0) > 50 ? '#ef4444' : '#06b6d4' }} />
                  </div>
                </div>
                <span className={`text-xs font-bold ${(c.avg_risk || 0) > 50 ? 'text-red-400' : 'text-cyan-400'}`}>{(c.avg_risk || 0).toFixed(1)}%</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ── Row 3: User Profiles ───────────────────────────── */}
      <div className="glass-card p-6">
        <h3 className="text-sm font-semibold text-white mb-4">Suspicious User Profiles</h3>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>User</th>
                <th>Events</th>
                <th>IPs</th>
                <th>Anomalies</th>
                <th>Avg Risk</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u, i) => (
                <tr key={i}>
                  <td className="font-mono text-cyan-300 text-xs">{u.user_id}</td>
                  <td>{u.total_events}</td>
                  <td>{u.unique_ips}</td>
                  <td className="text-red-400 font-semibold">{u.anomaly_count}</td>
                  <td>
                    <span className={`glow-badge ${u.avg_risk > 60 ? 'critical' : u.avg_risk > 30 ? 'high' : 'low'}`}>
                      {u.avg_risk.toFixed(1)}%
                    </span>
                  </td>
                  <td>{u.is_suspicious ? <span className="glow-badge critical">Suspicious</span> : <span className="glow-badge low">Normal</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
