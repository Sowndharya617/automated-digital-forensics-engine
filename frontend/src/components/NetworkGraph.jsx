import React, { useEffect, useRef, useState } from 'react';
import * as d3 from 'd3';

export default function NetworkGraph({ data, width = 800, height = 500 }) {
  const svgRef = useRef(null);
  const containerRef = useRef(null);
  const [tooltip, setTooltip] = useState(null);
  const [actualWidth, setActualWidth] = useState(width);

  // Responsive width
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const observer = new ResizeObserver(entries => {
      for (const entry of entries) {
        const w = entry.contentRect.width;
        if (w > 0) setActualWidth(w);
      }
    });
    observer.observe(container);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (!data || !data.nodes || !data.edges || !svgRef.current) return;
    if (data.nodes.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const w = actualWidth;
    const h = height;

    // Limit nodes for performance
    const maxNodes = 150;
    const nodeData = data.nodes.slice(0, maxNodes).map(n => ({ ...n }));
    const nodeIds = new Set(nodeData.map(n => n.id));
    const linkData = data.edges
      .filter(e => nodeIds.has(e.source) && nodeIds.has(e.target))
      .map(e => ({
        source: e.source,
        target: e.target,
        weight: e.weight || 1,
        relationship: e.relationship,
      }));

    // ── Risk-Based Color Scheme ────────────────────────────
    const riskColor = (risk) => {
      if (risk > 60) return '#ef4444';  // Red = High risk
      if (risk > 30) return '#f59e0b';  // Yellow = Medium
      return '#10b981';                  // Green = Low
    };

    const typeColor = {
      user: '#06b6d4',
      ip: '#3b82f6',
      device: '#8b5cf6',
      event: '#f59e0b',
    };

    // ── Definitions ──────────────────────────────────────────
    const defs = svg.append('defs');

    // Glow filter
    const filter = defs.append('filter').attr('id', 'glow');
    filter.append('feGaussianBlur').attr('stdDeviation', '4').attr('result', 'coloredBlur');
    const feMerge = filter.append('feMerge');
    feMerge.append('feMergeNode').attr('in', 'coloredBlur');
    feMerge.append('feMergeNode').attr('in', 'SourceGraphic');

    // Radial gradient for background
    const bgGradient = defs.append('radialGradient').attr('id', 'bgGrad');
    bgGradient.append('stop').attr('offset', '0%').attr('stop-color', 'rgba(6, 182, 212, 0.04)');
    bgGradient.append('stop').attr('offset', '100%').attr('stop-color', 'transparent');

    svg.append('rect').attr('width', w).attr('height', h).attr('fill', 'url(#bgGrad)');

    // ── Force Simulation ─────────────────────────────────────
    const simulation = d3.forceSimulation(nodeData)
      .force('link', d3.forceLink(linkData).id(d => d.id).distance(80).strength(0.3))
      .force('charge', d3.forceManyBody().strength(-150))
      .force('center', d3.forceCenter(w / 2, h / 2))
      .force('collision', d3.forceCollide().radius(25));

    // ── Links ────────────────────────────────────────────────
    const link = svg.append('g')
      .selectAll('line')
      .data(linkData)
      .join('line')
      .attr('stroke', d => {
        const wt = d.weight || 0;
        if (wt > 50) return 'rgba(239, 68, 68, 0.3)';
        if (wt > 20) return 'rgba(245, 158, 11, 0.25)';
        return 'rgba(255, 255, 255, 0.06)';
      })
      .attr('stroke-width', d => Math.max(0.5, Math.min(d.weight / 25, 2.5)));

    // ── Nodes ────────────────────────────────────────────────
    const node = svg.append('g')
      .selectAll('g')
      .data(nodeData)
      .join('g')
      .call(d3.drag()
        .on('start', (event, d) => {
          if (!event.active) simulation.alphaTarget(0.3).restart();
          d.fx = d.x; d.fy = d.y;
        })
        .on('drag', (event, d) => { d.fx = event.x; d.fy = event.y; })
        .on('end', (event, d) => {
          if (!event.active) simulation.alphaTarget(0);
          d.fx = null; d.fy = null;
        })
      );

    // Node circles — colored by RISK LEVEL
    node.append('circle')
      .attr('r', d => {
        const risk = d.risk_score || 0;
        return Math.max(5, Math.min(risk / 5 + 5, 16));
      })
      .attr('fill', d => {
        const risk = d.risk_score || 0;
        return riskColor(risk);
      })
      .attr('stroke', d => {
        // Outer ring shows node type
        return typeColor[d.type] || '#64748b';
      })
      .attr('stroke-width', 2)
      .attr('opacity', 0.9)
      .style('filter', d => (d.risk_score || 0) > 50 ? 'url(#glow)' : 'none')
      .style('cursor', 'pointer')
      .on('mouseover', (event, d) => {
        setTooltip({
          x: event.offsetX,
          y: event.offsetY,
          data: d,
        });
      })
      .on('mouseout', () => setTooltip(null));

    // Node labels
    node.append('text')
      .text(d => d.label?.length > 14 ? d.label.slice(0, 14) + '…' : d.label)
      .attr('text-anchor', 'middle')
      .attr('dy', d => {
        const risk = d.risk_score || 0;
        return Math.max(5, Math.min(risk / 5 + 5, 16)) + 14;
      })
      .attr('fill', '#94a3b8')
      .attr('font-size', '8px')
      .attr('font-family', 'Inter, sans-serif');

    // ── Tick ─────────────────────────────────────────────────
    simulation.on('tick', () => {
      // Constrain nodes within bounds
      nodeData.forEach(d => {
        d.x = Math.max(20, Math.min(w - 20, d.x));
        d.y = Math.max(20, Math.min(h - 20, d.y));
      });

      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);
      node.attr('transform', d => `translate(${d.x},${d.y})`);
    });

    return () => simulation.stop();
  }, [data, actualWidth, height]);

  return (
    <div ref={containerRef} className="graph-container relative" style={{ height }}>
      <svg ref={svgRef} width={actualWidth} height={height} />

      {/* Tooltip */}
      {tooltip && (
        <div
          className="absolute pointer-events-none z-50 px-4 py-3 rounded-xl border border-white/[0.08] text-xs"
          style={{
            left: Math.min(tooltip.x + 16, actualWidth - 200),
            top: tooltip.y - 10,
            background: 'rgba(10, 15, 30, 0.95)',
            backdropFilter: 'blur(12px)',
            boxShadow: '0 8px 32px rgba(0,0,0,0.5)',
          }}
        >
          <p className="font-semibold text-white mb-1">{tooltip.data.label}</p>
          <p className="text-slate-400">Type: <span className="text-slate-300">{tooltip.data.type}</span></p>
          <p className="text-slate-400">Risk: <span className={
            (tooltip.data.risk_score || 0) > 60 ? 'text-red-400' :
            (tooltip.data.risk_score || 0) > 30 ? 'text-amber-400' : 'text-emerald-400'
          }>{(tooltip.data.risk_score || 0).toFixed(1)}%</span></p>
          {tooltip.data.metadata?.event_count && (
            <p className="text-slate-400">Events: <span className="text-slate-300">{tooltip.data.metadata.event_count}</span></p>
          )}
          {tooltip.data.metadata?.anomaly_count > 0 && (
            <p className="text-slate-400">Anomalies: <span className="text-red-400">{tooltip.data.metadata.anomaly_count}</span></p>
          )}
        </div>
      )}

      {/* Legend — Risk-based */}
      <div className="absolute bottom-3 left-3 flex items-center gap-6 px-4 py-2.5 rounded-xl" style={{ background: 'rgba(10,15,30,0.9)', border: '1px solid rgba(255,255,255,0.06)' }}>
        <div className="flex items-center gap-4">
          <span className="text-[9px] text-slate-500 uppercase tracking-wider">Risk:</span>
          {[
            { label: 'High', color: '#ef4444' },
            { label: 'Medium', color: '#f59e0b' },
            { label: 'Low', color: '#10b981' },
          ].map(item => (
            <div key={item.label} className="flex items-center gap-1.5">
              <div className="w-3 h-3 rounded-full" style={{ background: item.color }} />
              <span className="text-[10px] text-slate-400">{item.label}</span>
            </div>
          ))}
        </div>
        <div className="w-px h-4 bg-white/10" />
        <div className="flex items-center gap-4">
          <span className="text-[9px] text-slate-500 uppercase tracking-wider">Type:</span>
          {[
            { label: 'User', color: '#06b6d4' },
            { label: 'IP', color: '#3b82f6' },
            { label: 'Device', color: '#8b5cf6' },
          ].map(item => (
            <div key={item.label} className="flex items-center gap-1.5">
              <div className="w-3 h-3 rounded-full border-2" style={{ borderColor: item.color, background: 'transparent' }} />
              <span className="text-[10px] text-slate-400">{item.label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
