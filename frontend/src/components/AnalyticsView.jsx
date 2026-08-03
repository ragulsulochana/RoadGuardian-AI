import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { BarChart3, TrendingUp, Activity, MapPin, Users, DollarSign, Zap } from 'lucide-react';
import { Bar, Line, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS, CategoryScale, LinearScale, BarElement, LineElement,
  PointElement, ArcElement, Tooltip, Legend, Filler
} from 'chart.js';
import { GlassCard, DashboardCard, KpiCard, ChartCard } from './ui/DesignSystem';

ChartJS.register(
  CategoryScale, LinearScale, BarElement, LineElement,
  PointElement, ArcElement, Tooltip, Legend, Filler
);

const CHART_DEFAULTS = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#0B1120',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      titleColor: '#F8FAFC',
      bodyColor: '#94A3B8',
      padding: 10,
      cornerRadius: 8,
    },
  },
};

const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];

export default function AnalyticsView() {
  const [activeRange, setActiveRange] = useState('12M');

  const barData = {
    labels: MONTHS,
    datasets: [{
      label: 'Reports',
      data: [142, 189, 210, 167, 234, 278, 312, 289, 251, 198, 267, 341],
      backgroundColor: 'rgba(124,58,237,0.7)',
      borderColor: '#7C3AED',
      borderWidth: 1,
      borderRadius: 6,
    }],
  };

  const lineData = {
    labels: MONTHS,
    datasets: [
      {
        label: 'Resolved',
        data: [128, 170, 198, 152, 218, 255, 294, 271, 234, 180, 248, 318],
        borderColor: '#22C55E',
        backgroundColor: 'rgba(34,197,94,0.08)',
        fill: true, tension: 0.4, pointRadius: 3,
        pointBackgroundColor: '#22C55E',
      },
      {
        label: 'Submitted',
        data: [142, 189, 210, 167, 234, 278, 312, 289, 251, 198, 267, 341],
        borderColor: '#7C3AED',
        backgroundColor: 'rgba(124,58,237,0.05)',
        fill: true, tension: 0.4, pointRadius: 3,
        pointBackgroundColor: '#7C3AED',
      },
    ],
  };

  const donutData = {
    labels: ['Pothole', 'Surface Cracks', 'Manhole', 'Waterlogging', 'Road Marking', 'Other'],
    datasets: [{
      data: [38, 22, 15, 12, 8, 5],
      backgroundColor: ['#7C3AED','#3B82F6','#22C55E','#F59E0B','#EF4444','#06B6D4'],
      borderColor: '#111827',
      borderWidth: 2,
      hoverOffset: 8,
    }],
  };

  const chartOpts = {
    ...CHART_DEFAULTS,
    scales: {
      x: { grid: { color: 'rgba(255,255,255,0.04)', drawTicks: false }, ticks: { color: '#94A3B8', font: { size: 10 } }, border: { display: false } },
      y: { grid: { color: 'rgba(255,255,255,0.04)', drawTicks: false }, ticks: { color: '#94A3B8', font: { size: 10 } }, border: { display: false } },
    },
  };

  const lineOpts = {
    ...chartOpts,
    plugins: {
      ...CHART_DEFAULTS.plugins,
      legend: {
        display: true,
        position: 'top',
        labels: { color: '#94A3B8', font: { size: 11 }, boxWidth: 12, usePointStyle: true },
      },
    },
  };

  const donutOpts = {
    ...CHART_DEFAULTS,
    cutout: '68%',
    plugins: {
      ...CHART_DEFAULTS.plugins,
      legend: {
        display: true,
        position: 'right',
        labels: { color: '#94A3B8', font: { size: 10 }, boxWidth: 10, usePointStyle: true },
      },
    },
  };

  const LEADERBOARD = [
    { name: 'Er. Rajesh Kumar',    ward: 'Ward 4',  completed: 48, score: 98, color: '#F59E0B' },
    { name: 'Er. Priya Natarajan', ward: 'Ward 2',  completed: 42, score: 95, color: '#94A3B8' },
    { name: 'Er. Kiran Subramaniam',ward:'Ward 11', completed: 37, score: 92, color: '#CD7F32' },
    { name: 'Er. Anand Selvam',    ward: 'Ward 7',  completed: 33, score: 89, color: '#94A3B8' },
    { name: 'Er. Meena Krishnan',  ward: 'Ward 9',  completed: 29, score: 86, color: '#94A3B8' },
  ];

  const WARD_HEATMAP = [
    { ward: 'Ward 4',  count: 48, severity: 'CRITICAL', color: '#EF4444' },
    { ward: 'Ward 2',  count: 36, severity: 'CRITICAL', color: '#EF4444' },
    { ward: 'Ward 11', count: 29, severity: 'HIGH',     color: '#F97316' },
    { ward: 'Ward 9',  count: 24, severity: 'HIGH',     color: '#F97316' },
    { ward: 'Ward 6',  count: 18, severity: 'MEDIUM',   color: '#F59E0B' },
    { ward: 'Ward 7',  count: 15, severity: 'MEDIUM',   color: '#F59E0B' },
    { ward: 'Ward 3',  count: 10, severity: 'LOW',      color: '#22C55E' },
    { ward: 'Ward 5',  count: 8,  severity: 'LOW',      color: '#22C55E' },
  ];

  return (
    <div className="space-y-8">
      {/* Header with Range Picker */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-black text-white">Analytics &amp; Intelligence</h1>
          <p className="text-xs text-[#94A3B8] mt-1">Spatial telemetry, performance leaderboards, and budget utilization.</p>
        </div>

        <div className="flex items-center gap-1.5 p-1 rounded-xl bg-white/[0.04] border border-white/10">
          {['7D', '30D', '12M'].map((r) => (
            <button
              key={r}
              onClick={() => setActiveRange(r)}
              className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                activeRange === r
                  ? 'bg-[#7C3AED] text-white shadow-md'
                  : 'text-[#94A3B8] hover:text-white'
              }`}
            >
              {r}
            </button>
          ))}
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <KpiCard title="Total Reports" value={3241} change="↑ 18% vs last month" subtext="Monthly volume" color="#7C3AED" icon={Activity} />
        <KpiCard title="Resolved" value={2918} change="90.1% resolution rate" subtext="Cleared cases" color="#22C55E" icon={TrendingUp} />
        <KpiCard title="Critical Hazards" value={89} change="12 pending SLA breach" subtext="Action required" color="#EF4444" icon={Zap} />
        <KpiCard title="Budget Utilised" value="₹3.57 Cr" change="59.5% allocated" subtext="FY2026 Municipal Fund" color="#F59E0B" icon={DollarSign} />
      </div>

      {/* Main Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-8">
          <ChartCard title="Monthly Hazard Reports (2026)" subtitle="Defect volume trend by month">
            <Bar data={barData} options={chartOpts} />
          </ChartCard>
        </div>
        <div className="lg:col-span-4">
          <ChartCard title="Hazard Type Breakdown" subtitle="Distribution across 6 categories">
            <Doughnut data={donutData} options={donutOpts} />
          </ChartCard>
        </div>
      </div>

      {/* Trend Analysis */}
      <ChartCard title="Submission vs Resolution Trend (12M)" subtitle="Comparative operational performance">
        <Line data={lineData} options={lineOpts} />
      </ChartCard>

      {/* Leaderboard & Heatmap Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Leaderboard */}
        <div className="lg:col-span-6">
          <DashboardCard title="Engineer Performance Leaderboard" subtitle="Top field personnel by completion score">
            <div className="divide-y divide-white/[0.06]">
              {LEADERBOARD.map((eng, i) => (
                <div key={eng.name} className="py-3 flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-7 h-7 rounded-lg bg-white/5 border border-white/10 font-mono text-xs font-bold text-white flex items-center justify-center">
                      #{i + 1}
                    </div>
                    <div>
                      <h4 className="text-xs font-bold text-white">{eng.name}</h4>
                      <p className="text-[10px] text-[#94A3B8]">{eng.ward} • {eng.completed} jobs done</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="text-sm font-black" style={{ color: eng.color }}>{eng.score}</span>
                    <span className="text-[10px] text-[#94A3B8] block">Score</span>
                  </div>
                </div>
              ))}
            </div>
          </DashboardCard>
        </div>

        {/* Heatmap */}
        <div className="lg:col-span-6">
          <DashboardCard title="Ward Hazard Density Heatmap" subtitle="Defect concentration across municipal wards">
            <div className="grid grid-cols-2 gap-3">
              {WARD_HEATMAP.map((ward) => (
                <div
                  key={ward.ward}
                  className="p-3 rounded-xl bg-[#050816] border border-white/10 space-y-2"
                >
                  <div className="flex justify-between items-center text-xs">
                    <span className="font-bold text-white">{ward.ward}</span>
                    <span className="font-mono font-bold" style={{ color: ward.color }}>{ward.count} cases</span>
                  </div>
                  <div className="w-full bg-white/10 h-1.5 rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full"
                      style={{ width: `${(ward.count / 48) * 100}%`, background: ward.color }}
                    />
                  </div>
                  <span className="text-[9px] text-[#94A3B8] uppercase font-semibold block">{ward.severity}</span>
                </div>
              ))}
            </div>
          </DashboardCard>
        </div>

      </div>
    </div>
  );
}
