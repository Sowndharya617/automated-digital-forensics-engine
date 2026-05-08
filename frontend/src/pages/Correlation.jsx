import React, { useState } from 'react';
import NetworkGraph from '../components/NetworkGraph';
import {
  GitBranch, AlertTriangle, Users, Globe, Link2, Eye,
  ChevronDown, ChevronUp, Search, Shield, Fingerprint
} from 'lucide-react';

export default function Correlation({ analysisData }) {
  const [expandedCase, setExpandedCase] = useState(null);
  const [caseFilter, setCaseFilter] = useState('all');

  const d = analysisData;
  if (!d || !d.graph) return (
    <div className="flex items-center justify-center h-[60vh]">
      <div className="text-center">
        <GitBranch className="w-12 h-12 text-slate-700 mx-auto mb-4" />
        <p className="text-lg font-semibold text-slate-400">No Graph Data</p>
        <p className="text-sm text-slate-600 mt-2">Run analysis from Dashboard to build correlation graph.</p>
      </div>
    </div>
  );

  const graph = d.graph;
  const clusters = graph.clusters || [];
  const patterns = graph.suspicious_patterns || [];
  const correlationCases = d.correlation_cases || [];

  const filteredCases = caseFilter === 'all'
    ? correlationCases
    : correlationCases.filter(c => c.correlation_type === caseFilter);

  const caseTypeColors = {
    ip_match: { bg: 'rgba(59, 130, 246, 0.08)', border: 'rgba(59, 130, 246, 0.15)', dot: '#3b82f6', label: 'IP Match' },
    temporal_pattern: { bg: 'rgba(245, 158, 11, 0.08)', border: 'rgba(245, 158, 11, 0.15)', dot: '#f59e0b', label: 'Time Pattern' },
    behavior_match: { bg: 'rgba(139, 92, 246, 0.08)', border: 'rgba(139, 92, 246, 0.15)', dot: '#8b5cf6', label: 'Behavior Match' },
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Link2 className="w-5 h-5 text-cyan-400" />
          Crime Correlation Engine
        </h2>
        <p className="text-sm text-slate-500 mt-1">{graph.nodes?.length} entities • {graph.edges?.length} connections • {correlationCases.length} cases</p>
      </div>

      {/* ── Stats ──────────────────────────────────────────── */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <div className="glass-card p-5 text-center">
          <Users className="w-5 h-5 text-cyan-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-white">{graph.nodes?.filter(n => n.type === 'user').length || 0}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Users</p>
        </div>
        <div className="glass-card p-5 text-center">
          <Globe className="w-5 h-5 text-blue-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-white">{graph.nodes?.filter(n => n.type === 'ip').length || 0}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">IP Addresses</p>
        </div>
        <div className="glass-card p-5 text-center">
          <GitBranch className="w-5 h-5 text-purple-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-white">{clusters.length}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Clusters</p>
        </div>
        <div className="glass-card p-5 text-center">
          <AlertTriangle className="w-5 h-5 text-amber-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-white">{patterns.length}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Patterns</p>
        </div>
        <div className="glass-card p-5 text-center">
          <Link2 className="w-5 h-5 text-red-400 mx-auto mb-2" />
          <p className="text-2xl font-bold text-white">{correlationCases.length}</p>
          <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Cases</p>
        </div>
      </div>

      {/* ── Network Graph ──────────────────────────────────── */}
      <div className="glass-card p-4">
        <NetworkGraph data={graph} width={900} height={520} />
      </div>

      {/* ── Explainable Correlation Cases ───────────────────── */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-semibold text-white flex items-center gap-2">
            <Eye className="w-4 h-4 text-cyan-400" />
            Why These Are Connected
          </h3>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCaseFilter('all')}
              className={`px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all ${caseFilter === 'all' ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/20' : 'text-slate-500 hover:text-slate-300 border border-white/[0.06]'}`}
            >
              All ({correlationCases.length})
            </button>
            {Object.entries(caseTypeColors).map(([type, tc]) => {
              const count = correlationCases.filter(c => c.correlation_type === type).length;
              if (count === 0) return null;
              return (
                <button
                  key={type}
                  onClick={() => setCaseFilter(type === caseFilter ? 'all' : type)}
                  className={`px-3 py-1.5 rounded-lg text-[11px] font-medium transition-all ${caseFilter === type ? 'border' : 'border border-white/[0.06] text-slate-500 hover:text-slate-300'}`}
                  style={caseFilter === type ? { background: tc.bg, borderColor: tc.border, color: tc.dot } : {}}
                >
                  {tc.label} ({count})
                </button>
              );
            })}
          </div>
        </div>

        <div className="space-y-3">
          {filteredCases.length === 0 && (
            <div className="text-center py-8 text-slate-600 text-sm">No correlation cases found.</div>
          )}
          {filteredCases.map((c, i) => {
            const tc = caseTypeColors[c.correlation_type] || caseTypeColors.ip_match;
            const isExpanded = expandedCase === c.case_id;

            return (
              <div key={c.case_id} className="glass-card overflow-hidden">
                <div className="h-0.5" style={{ background: tc.dot }} />
                <div className="p-5">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: tc.bg, border: `1px solid ${tc.border}` }}>
                        <Link2 className="w-5 h-5" style={{ color: tc.dot }} />
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <h4 className="text-sm font-semibold text-white font-mono">{c.case_id}</h4>
                          <span className="px-2 py-0.5 rounded text-[10px] font-medium" style={{ background: tc.bg, border: `1px solid ${tc.border}`, color: tc.dot }}>
                            {tc.label}
                          </span>
                          <span className={`glow-badge ${c.risk_level === 'High' ? 'critical' : c.risk_level === 'Medium' ? 'high' : 'low'}`}>
                            {c.risk_level}
                          </span>
                        </div>
                        <p className="text-xs text-slate-500 mt-0.5">
                          Pivot: <span className="text-slate-400 font-mono">{c.pivot_entity}</span> • {c.event_count} events
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-lg font-bold text-white">{(c.confidence_score * 100).toFixed(1)}%</p>
                      <p className="text-[10px] text-slate-500">Confidence</p>
                    </div>
                  </div>

                  {/* Connected Entities */}
                  <div className="flex flex-wrap gap-1.5 mb-3">
                    {c.connected_entities?.map((entity, ei) => (
                      <span key={ei} className="px-2 py-1 rounded-md text-[10px] font-mono text-cyan-300 bg-cyan-500/10 border border-cyan-500/20">
                        {entity}
                      </span>
                    ))}
                  </div>

                  {/* Correlation Reasons */}
                  <div className="space-y-1.5">
                    {c.correlation_reasons?.slice(0, isExpanded ? undefined : 2).map((reason, ri) => (
                      <div key={ri} className="flex items-start gap-2 p-2.5 rounded-lg" style={{ background: tc.bg, border: `1px solid ${tc.border}` }}>
                        <Eye className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" style={{ color: tc.dot }} />
                        <p className="text-xs text-slate-300">{reason}</p>
                      </div>
                    ))}
                  </div>

                  {c.correlation_reasons?.length > 2 && (
                    <button
                      onClick={() => setExpandedCase(isExpanded ? null : c.case_id)}
                      className="mt-2 flex items-center gap-1 text-[11px] text-cyan-400 hover:text-cyan-300 transition-colors cursor-pointer"
                    >
                      {isExpanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                      {isExpanded ? 'Show less' : `+${c.correlation_reasons.length - 2} more reasons`}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* ── Clusters & Patterns ────────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Suspicious Clusters</h3>
          <div className="space-y-3 max-h-[300px] overflow-y-auto">
            {clusters.length === 0 && <p className="text-sm text-slate-600">No suspicious clusters detected.</p>}
            {clusters.slice(0, 8).map((c, i) => (
              <div key={i} className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-semibold text-slate-300">Cluster #{c.cluster_id}</span>
                  <span className={`glow-badge ${c.avg_risk > 50 ? 'critical' : c.avg_risk > 25 ? 'high' : 'medium'}`}>{c.avg_risk?.toFixed(1)}% risk</span>
                </div>
                <p className="text-xs text-slate-500">{c.size} entities • Density: {c.density}</p>
                {c.users?.length > 0 && <p className="text-xs text-slate-400 mt-1">Users: <span className="text-cyan-400 font-mono">{c.users.slice(0, 3).join(', ')}</span></p>}
                {c.ips?.length > 0 && <p className="text-xs text-slate-400 mt-1">IPs: <span className="text-blue-400 font-mono">{c.ips.slice(0, 3).join(', ')}</span></p>}
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card p-6">
          <h3 className="text-sm font-semibold text-white mb-4">Attack Patterns (Centrality)</h3>
          <div className="space-y-3 max-h-[300px] overflow-y-auto">
            {patterns.length === 0 && <p className="text-sm text-slate-600">No repeated patterns found.</p>}
            {patterns.map((p, i) => (
              <div key={i} className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-mono text-cyan-300">{p.label}</span>
                  <span className="glow-badge high">Centrality: {p.centrality?.toFixed(3)}</span>
                </div>
                <p className="text-xs text-slate-500">Type: {p.type} • Risk: {p.risk_score?.toFixed(1)}% • Connected: {p.connected_entities}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
