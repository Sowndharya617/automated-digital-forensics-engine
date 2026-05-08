import React, { useState } from 'react';
import {
  Activity, AlertTriangle, Users, ShieldAlert, Upload, Zap, TrendingUp,
  UserCog, FileWarning, Link2, Fingerprint, Eye
} from 'lucide-react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, BarChart, Bar, Cell
} from 'recharts';
import StatCard from '../components/StatCard';

const API = 'http://localhost:8000';

export default function Dashboard({ analysisData, setAnalysisData }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingDemo, setLoadingDemo] = useState(false);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await fetch(`${API}/api/quick-analyze`, { method: 'POST', body: formData });
      const data = await res.json();
      if (data.status === 'success') setAnalysisData(data);
      else alert(data.detail || 'Analysis failed');
    } catch (err) {
      alert('Backend not reachable. Start the FastAPI server.');
    }
    setLoading(false);
  };

  const handleDemo = async () => {
    setLoadingDemo(true);
    try {
      const genRes = await fetch(`${API}/api/generate-demo?num_records=10000`, { method: 'POST' });
      const genData = await genRes.json();
      if (genData.dataset_id) {
        const res = await fetch(`${API}/api/analyze?dataset_id=${genData.dataset_id}`, { method: 'POST' });
        const data = await res.json();
        if (data.status === 'success') setAnalysisData(data);
      }
    } catch {
      alert('Backend not reachable.');
    }
    setLoadingDemo(false);
  };

  const d = analysisData;
  const insights = d?.insights || {};
  const severityData = d?.model_results?.clustering?.clusters?.map((c, i) => ({ name: `C${c.cluster_id}`, size: c.size, risk: c.avg_risk || 0 })) || [];
  const timelineData = d?.temporal_analysis?.daily_timeline?.map(t => ({ date: t.date?.slice(5), events: t.total, anomalies: t.anomalies, risk: Math.round(t.avg_risk || t.risk_avg || 0) })) || [];
  const attackData = d?.attack_distribution?.slice(0, 6).map(a => ({ name: a.activity_type?.replace('_', ' '), count: a.count, risk: a.avg_risk })) || [];
  const COLORS = ['#06b6d4', '#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981'];

  return (
    <div className="space-y-6 animate-fade-in">
      {/* ── Upload Section ──────────────────────────────────── */}
      {!d && (
        <div className="glass-card p-8">
          <div className="flex flex-col lg:flex-row items-center gap-6">
            <div className="flex-1">
              <h2 className="text-xl font-bold text-white mb-2">Crime Intelligence Hub</h2>
              <p className="text-sm text-slate-400 mb-5">Upload forensic CSV data or generate a demo dataset to begin AI-driven investigation and profiling.</p>
              <form onSubmit={handleUpload} className="flex flex-wrap gap-3">
                <input type="file" accept=".csv" onChange={e => setFile(e.target.files[0])} className="flex-1 min-w-[200px] text-sm text-slate-400 file:mr-3 file:py-2.5 file:px-5 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-cyan-500/10 file:text-cyan-300 hover:file:bg-cyan-500/20 cursor-pointer" id="file-upload" />
                <button type="submit" disabled={loading || !file} className="btn-primary" id="btn-upload">
                  {loading ? <div className="spinner w-4 h-4" /> : <><Upload className="w-4 h-4" /><span>Analyze</span></>}
                </button>
              </form>
            </div>
            <div className="flex items-center gap-4">
              <div className="h-12 w-px bg-white/[0.06] hidden lg:block" />
              <button onClick={handleDemo} disabled={loadingDemo} className="btn-primary bg-gradient-to-r from-purple-600 to-blue-600" style={{ background: 'linear-gradient(135deg, #8b5cf6, #3b82f6)' }} id="btn-demo">
                {loadingDemo ? <div className="spinner w-4 h-4" /> : <><Zap className="w-4 h-4" /><span>Demo Dataset</span></>}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Human-Friendly Insight Cards ────────────────────── */}
      {d && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            <StatCard
              icon={Activity}
              label="Suspicious Activities"
              value={`${(d.anomalies_detected || 0).toLocaleString()} detected`}
              trend="up"
              trendValue={`${((d.anomalies_detected / d.total_analyzed) * 100).toFixed(1)}% of total`}
              color="cyan"
              delay={0}
            />
            <StatCard
              icon={UserCog}
              label="High-Risk Individuals"
              value={`${insights.high_risk_individuals || 0} identified`}
              trend="up"
              trendValue={`${insights.medium_risk_individuals || 0} medium risk`}
              color="red"
              delay={100}
            />
            <StatCard
              icon={FileWarning}
              label="Critical Alerts"
              value={`${insights.critical_alerts || 0} active`}
              trendValue={`${(d.human_alerts?.length || 0)} total alerts`}
              color="amber"
              delay={200}
            />
            <StatCard
              icon={Link2}
              label="Threat Correlations"
              value={`${insights.active_threat_cases || 0} cases`}
              trendValue={`${insights.total_profiles_generated || 0} profiles`}
              color="purple"
              delay={300}
            />
          </div>

          {/* ── CCS Score + Quick Insights ─────────────────── */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            <div className="glass-card p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Correlation Confidence</p>
                  <p className="text-3xl font-extrabold mt-1 gradient-text">{(d.correlation_score * 100).toFixed(1)}%</p>
                  <p className="text-xs text-slate-500 mt-1">CCS = (similarity + temporal + behavioral)</p>
                </div>
                <div className="w-20 h-20 rounded-full flex items-center justify-center" style={{ background: `conic-gradient(#06b6d4 ${d.correlation_score * 360}deg, rgba(255,255,255,0.04) 0deg)` }}>
                  <div className="w-14 h-14 rounded-full bg-surface-900 flex items-center justify-center text-sm font-bold text-cyan-400" style={{ background: '#0a0f1e' }}>{(d.correlation_score * 100).toFixed(0)}%</div>
                </div>
              </div>
            </div>

            {/* Top Human Alerts Preview */}
            <div className="glass-card p-6 lg:col-span-2">
              <h3 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-amber-400" />
                Latest Intelligence Alerts
              </h3>
              <div className="space-y-2 max-h-[180px] overflow-y-auto pr-2">
                {(d.human_alerts || []).slice(0, 5).map((alert, i) => (
                  <div key={i} className="flex items-start gap-3 p-3 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                    <div className={`w-2 h-2 rounded-full mt-1.5 flex-shrink-0 ${
                      alert.severity === 'critical' ? 'bg-red-500' :
                      alert.severity === 'high' ? 'bg-amber-500' :
                      alert.severity === 'medium' ? 'bg-blue-500' : 'bg-emerald-500'
                    }`} />
                    <div className="flex-1 min-w-0">
                      <p className="text-xs text-slate-300 leading-relaxed">{alert.description}</p>
                      <p className="text-[10px] text-slate-500 mt-1 font-mono">{alert.user_id} • Risk: {alert.risk_score?.toFixed(1)}%</p>
                    </div>
                  </div>
                ))}
                {(!d.human_alerts || d.human_alerts.length === 0) && (
                  <p className="text-xs text-slate-600 text-center py-4">No intelligence alerts generated.</p>
                )}
              </div>
            </div>
          </div>

          {/* ── Charts ───────────────────────────────────────── */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {/* Timeline */}
            <div className="glass-card p-6">
              <h3 className="text-sm font-semibold text-white mb-4">Activity Timeline</h3>
              <ResponsiveContainer width="100%" height={250}>
                <AreaChart data={timelineData}>
                  <defs>
                    <linearGradient id="colorEvents" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="colorAnomalies" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
                  <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748b' }} />
                  <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
                  <Tooltip contentStyle={{ background: 'rgba(10,15,30,0.95)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '12px', fontSize: '12px' }} />
                  <Area type="monotone" dataKey="events" stroke="#06b6d4" fill="url(#colorEvents)" strokeWidth={2} />
                  <Area type="monotone" dataKey="anomalies" stroke="#ef4444" fill="url(#colorAnomalies)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Attack Types */}
            <div className="glass-card p-6">
              <h3 className="text-sm font-semibold text-white mb-4">Event Distribution</h3>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={attackData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
                  <XAxis dataKey="name" tick={{ fontSize: 9, fill: '#64748b' }} angle={-20} textAnchor="end" height={60} />
                  <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
                  <Tooltip contentStyle={{ background: 'rgba(10,15,30,0.95)', border: '1px solid rgba(255,255,255,0.08)', borderRadius: '12px', fontSize: '12px' }} />
                  <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                    {attackData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} fillOpacity={0.8} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* ── ML Model Results ─────────────────────────────── */}
          <div className="glass-card p-6">
            <h3 className="text-sm font-semibold text-white mb-4">ML Model Performance</h3>
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {['random_forest', 'svm'].map(model => {
                const m = d.model_results?.classification?.[model];
                if (!m) return null;
                return (
                  <React.Fragment key={model}>
                    <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                      <p className="text-[10px] text-slate-500 uppercase tracking-wider">{model.replace('_', ' ')} Accuracy</p>
                      <p className="text-2xl font-bold text-white mt-1">{(m.accuracy * 100).toFixed(1)}%</p>
                    </div>
                    <div className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                      <p className="text-[10px] text-slate-500 uppercase tracking-wider">{model.replace('_', ' ')} F1</p>
                      <p className="text-2xl font-bold text-white mt-1">{(m.f1_score * 100).toFixed(1)}%</p>
                    </div>
                  </React.Fragment>
                );
              })}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
