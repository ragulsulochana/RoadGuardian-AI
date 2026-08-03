import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Shield, Users, Activity, Wrench, Zap, BarChart3, Lock, LogOut,
  Bell, ChevronRight, Menu, X, Cpu, Search, LayoutDashboard, FileText,
  Settings, HelpCircle, AlertTriangle, MapPin, CheckCircle2, Moon, Sun,
  Clock, DollarSign, TrendingUp, RefreshCcw, Check, Sparkles,
  Upload, Navigation
} from 'lucide-react';

/* ============================================================
   DESIGN SYSTEM TOKENS — Enterprise Azure / IBM Blue Palette
   ============================================================ */
export const COLOR_PALETTE = {
  bg: '#050816',
  sidebar: '#0B1120',
  card: '#111827',
  primary: '#0D47A1',
  secondary: '#2196F3',
  accent: '#90CAF9',
  softBg: '#E3F2FD',
  success: '#22C55E',
  warning: '#F59E0B',
  danger: '#EF4444',
  text: '#F8FAFC',
  textMuted: '#94A3B8',
  border: 'rgba(255, 255, 255, 0.08)',
};

/* Animated Counter Component */
export function AnimatedCounter({ value, suffix = '', duration = 1.2 }) {
  const [count, setCount] = useState(0);

  useEffect(() => {
    let start = 0;
    const num = typeof value === 'number' ? value : parseFloat(value);
    if (isNaN(num)) return;
    const steps = 30;
    const increment = num / steps;
    const stepTime = (duration * 1000) / steps;

    const timer = setInterval(() => {
      start += increment;
      if (start >= num) {
        setCount(num);
        clearInterval(timer);
      } else {
        setCount(Math.floor(start * 10) / 10);
      }
    }, stepTime);

    return () => clearInterval(timer);
  }, [value, duration]);

  if (typeof value !== 'number' && isNaN(parseFloat(value))) {
    return <span>{value}{suffix}</span>;
  }

  return (
    <span>
      {Number.isInteger(count) ? count : count.toFixed(1)}
      {suffix}
    </span>
  );
}

/* Glass Card Primitive */
export function GlassCard({
  children,
  className = '',
  glow = false,
  hover = true,
  onClick,
  style = {}
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: 'easeOut' }}
      whileHover={hover ? { y: -3, transition: { duration: 0.2 } } : undefined}
      onClick={onClick}
      className={`relative rounded-[20px] overflow-hidden backdrop-blur-xl bg-[#111827]/85 border border-white/[0.08] shadow-2xl ${
        glow ? 'shadow-[0_0_35px_-5px_rgba(33,150,243,0.3)] border-[#2196F3]/40' : ''
      } ${onClick ? 'cursor-pointer' : ''} ${className}`}
      style={style}
    >
      <div className="absolute top-0 left-0 right-0 h-[1px] bg-gradient-to-r from-transparent via-white/15 to-transparent pointer-events-none" />
      {children}
    </motion.div>
  );
}

export function DashboardCard({ title, subtitle, action, children, className = '', glow = false }) {
  return (
    <GlassCard className={`p-6 ${className}`} glow={glow}>
      {(title || action) && (
        <div className="flex items-center justify-between mb-5 pb-3 border-b border-white/[0.06]">
          <div>
            {title && <h3 className="text-base font-bold text-white tracking-tight flex items-center gap-2">{title}</h3>}
            {subtitle && <p className="text-xs text-[#94A3B8] mt-0.5">{subtitle}</p>}
          </div>
          {action && <div>{action}</div>}
        </div>
      )}
      {children}
    </GlassCard>
  );
}

export function ChartCard({ title, subtitle, action, children }) {
  return (
    <DashboardCard title={title} subtitle={subtitle} action={action}>
      <div className="w-full min-h-[240px] flex items-center justify-center">
        {children}
      </div>
    </DashboardCard>
  );
}

/* Badges */
export function StatusBadge({ status }) {
  const map = {
    ACTIVE:      { bg: 'rgba(34,197,94,0.12)', border: 'rgba(34,197,94,0.3)', color: '#22C55E', label: 'Active' },
    IN_PROGRESS: { bg: 'rgba(33,150,243,0.12)', border: 'rgba(33,150,243,0.3)', color: '#2196F3', label: 'In Progress' },
    PENDING:     { bg: 'rgba(245,158,11,0.12)', border: 'rgba(245,158,11,0.3)', color: '#F59E0B', label: 'Pending' },
    RESOLVED:    { bg: 'rgba(34,197,94,0.12)', border: 'rgba(34,197,94,0.3)', color: '#22C55E', label: 'Resolved' },
    COMPLETED:   { bg: 'rgba(34,197,94,0.12)', border: 'rgba(34,197,94,0.3)', color: '#22C55E', label: 'Completed' },
    EN_ROUTE:    { bg: 'rgba(144,202,249,0.12)', border: 'rgba(144,202,249,0.3)', color: '#90CAF9', label: 'En Route' },
    CRITICAL:    { bg: 'rgba(239,68,68,0.12)', border: 'rgba(239,68,68,0.3)', color: '#EF4444', label: 'Critical' },
  };

  const s = map[status] || { bg: 'rgba(148,163,184,0.12)', border: 'rgba(148,163,184,0.3)', color: '#94A3B8', label: status };

  return (
    <span
      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-semibold tracking-wide"
      style={{ background: s.bg, border: `1px solid ${s.border}`, color: s.color }}
    >
      <span className="w-1.5 h-1.5 rounded-full animate-ping" style={{ background: s.color }} />
      {s.label}
    </span>
  );
}

export function PriorityBadge({ priority }) {
  const map = {
    CRITICAL: { bg: 'rgba(239,68,68,0.15)', border: 'rgba(239,68,68,0.35)', color: '#EF4444' },
    HIGH:     { bg: 'rgba(245,158,11,0.15)', border: 'rgba(245,158,11,0.35)', color: '#F59E0B' },
    MEDIUM:   { bg: 'rgba(33,150,243,0.15)', border: 'rgba(33,150,243,0.35)', color: '#2196F3' },
    LOW:      { bg: 'rgba(34,197,94,0.15)', border: 'rgba(34,197,94,0.35)', color: '#22C55E' },
  };

  const p = map[priority] || map.MEDIUM;

  return (
    <span
      className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md text-[10px] font-black uppercase tracking-wider"
      style={{ background: p.bg, border: `1px solid ${p.border}`, color: p.color }}
    >
      {priority}
    </span>
  );
}

/* Mini SVG Sparkline Component */
function Sparkline({ color = '#2196F3' }) {
  const strokeColor = color || '#2196F3';
  return (
    <svg className="w-16 h-8 opacity-80" viewBox="0 0 60 25" fill="none">
      <path
        d="M2,18 Q12,8 22,14 T42,6 T58,12"
        stroke={strokeColor}
        strokeWidth="2"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M2,18 Q12,8 22,14 T42,6 T58,12 L58,25 L2,25 Z"
        fill={strokeColor}
        opacity="0.15"
      />
    </svg>
  );
}

/* KPI Card */
export function KpiCard({ title, value, suffix = '', change, subtext, icon: Icon, color = '#2196F3', onClick }) {
  return (
    <GlassCard onClick={onClick} className="p-5 flex flex-col justify-between group" glow={true}>
      <div className="flex items-start justify-between gap-2">
        <div>
          <span className="text-xs font-semibold text-[#94A3B8] uppercase tracking-wider">{title}</span>
          <div className="text-3xl font-black text-white mt-2 flex items-baseline gap-1">
            <AnimatedCounter value={value} suffix={suffix} />
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Sparkline color={color} />
          {Icon && (
            <div
              className="w-11 h-11 rounded-xl flex items-center justify-center shadow-lg transition-transform duration-300 group-hover:scale-110 flex-shrink-0"
              style={{ background: `${color}18`, border: `1px solid ${color}35` }}
            >
              <Icon className="w-5 h-5" style={{ color }} />
            </div>
          )}
        </div>
      </div>

      {(change || subtext) && (
        <div className="mt-4 pt-3 border-t border-white/[0.06] flex items-center justify-between text-xs">
          {change && (
            <span className="font-semibold flex items-center gap-1" style={{ color: change.startsWith('+') || change.includes('↑') ? '#22C55E' : '#EF4444' }}>
              {change}
            </span>
          )}
          {subtext && <span className="text-[#94A3B8] font-medium">{subtext}</span>}
        </div>
      )}
    </GlassCard>
  );
}

export function MetricCard({ label, value, unit = '', color = '#2196F3', icon: Icon }) {
  return (
    <GlassCard className="p-4 flex items-center gap-4">
      {Icon && (
        <div
          className="w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0"
          style={{ background: `${color}15`, border: `1px solid ${color}30` }}
        >
          <Icon className="w-6 h-6" style={{ color }} />
        </div>
      )}
      <div>
        <div className="text-2xl font-black text-white">
          <AnimatedCounter value={value} suffix={unit} />
        </div>
        <div className="text-xs text-[#94A3B8] font-medium mt-0.5">{label}</div>
      </div>
    </GlassCard>
  );
}

/* Agent Card with Progress Ring */
export function AgentCard({ agent }) {
  const Icon = agent.icon || Zap;
  const color = agent.color || '#2196F3';

  return (
    <GlassCard className="p-5 flex flex-col justify-between h-full" glow={agent.status === 'ACTIVE'}>
      <div>
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center gap-3">
            <div
              className="w-11 h-11 rounded-xl flex items-center justify-center shadow-md"
              style={{ background: `${color}18`, border: `1px solid ${color}35` }}
            >
              <Icon className="w-5 h-5" style={{ color }} />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">{agent.name}</h4>
              <span className="text-[11px] text-[#94A3B8] font-mono">{agent.category || 'AI Agent Service'}</span>
            </div>
          </div>
          <StatusBadge status={agent.status} />
        </div>

        {agent.desc && (
          <p className="text-xs text-[#94A3B8] mb-4 leading-relaxed line-clamp-2">{agent.desc}</p>
        )}

        <div className="grid grid-cols-2 gap-2 mb-4">
          <div className="bg-[#050816]/60 p-2.5 rounded-xl border border-white/[0.05]">
            <span className="text-[10px] text-[#94A3B8] uppercase font-bold tracking-wider">Latency</span>
            <div className="text-xs font-mono font-bold text-[#22C55E] mt-0.5">{agent.latency || '24ms'}</div>
          </div>
          <div className="bg-[#050816]/60 p-2.5 rounded-xl border border-white/[0.05]">
            <span className="text-[10px] text-[#94A3B8] uppercase font-bold tracking-wider">Accuracy</span>
            <div className="text-xs font-mono font-bold text-[#2196F3] mt-0.5">{agent.accuracy || '98.4%'}</div>
          </div>
          <div className="bg-[#050816]/60 p-2.5 rounded-xl border border-white/[0.05]">
            <span className="text-[10px] text-[#94A3B8] uppercase font-bold tracking-wider">CPU Load</span>
            <div className="text-xs font-mono font-bold text-[#F59E0B] mt-0.5">{agent.cpu || '14.2%'}</div>
          </div>
          <div className="bg-[#050816]/60 p-2.5 rounded-xl border border-white/[0.05]">
            <span className="text-[10px] text-[#94A3B8] uppercase font-bold tracking-wider">RAM Usage</span>
            <div className="text-xs font-mono font-bold text-[#90CAF9] mt-0.5">{agent.memory || '1.2 GB'}</div>
          </div>
        </div>
      </div>

      <div>
        <div className="flex justify-between items-center text-[11px] mb-1.5">
          <span className="text-[#94A3B8] font-medium">Health Index</span>
          <span className="text-[#22C55E] font-mono font-bold">100% Operational</span>
        </div>
        <div className="w-full bg-white/[0.06] h-1.5 rounded-full overflow-hidden">
          <div
            className="h-full rounded-full transition-all duration-500"
            style={{ width: '100%', background: `linear-gradient(90deg, #0D47A1, #2196F3, #22C55E)` }}
          />
        </div>
      </div>
    </GlassCard>
  );
}

/* Timeline Component */
export function Timeline({ items }) {
  return (
    <div className="space-y-4 relative before:absolute before:left-3.5 before:top-3 before:bottom-3 before:w-0.5 before:bg-white/10">
      {items.map((item, i) => (
        <div key={i} className="relative flex items-start gap-4 pl-8">
          <div
            className={`absolute left-1.5 top-1 w-4.5 h-4.5 rounded-full border-2 flex items-center justify-center text-[9px] ${
              item.completed
                ? 'bg-[#22C55E] border-[#22C55E] text-black font-bold'
                : 'bg-[#0B1120] border-white/20 text-[#94A3B8]'
            }`}
          >
            {item.completed ? '✓' : i + 1}
          </div>
          <div className="flex-1 bg-[#0B1120]/60 p-3 rounded-xl border border-white/[0.06]">
            <div className="flex justify-between items-center">
              <h5 className="text-xs font-bold text-white">{item.title}</h5>
              {item.time && <span className="text-[10px] font-mono text-[#94A3B8]">{item.time}</span>}
            </div>
            {item.desc && <p className="text-[11px] text-[#94A3B8] mt-1">{item.desc}</p>}
          </div>
        </div>
      ))}
    </div>
  );
}

/* Sidebar Navigation */
export function Sidebar({ activeTab, onTabChange, sidebarOpen, onClose }) {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'citizen', label: 'Citizen Portal', icon: Users },
    { id: 'admin', label: 'Operations Console', icon: Activity },
    { id: 'engineer', label: 'Engineer Field', icon: Wrench },
    { id: 'agents', label: 'AI Agents', icon: Zap },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 },
    { id: 'reports', label: 'Reports', icon: FileText },
    { id: 'settings', label: 'Settings', icon: Settings },
    { id: 'auth', label: 'Authentication', icon: Lock },
  ];

  const systemHealth = [
    { label: 'Vision Agent', ms: '34ms' },
    { label: 'Geo Agent', ms: '18ms' },
    { label: 'Severity Agent', ms: '12ms' },
    { label: 'Dispatch Agent', ms: '28ms' },
    { label: 'Database', ms: 'LIVE' },
  ];

  return (
    <>
      {sidebarOpen && (
        <div className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm lg:hidden" onClick={onClose} />
      )}
      <aside
        className={`fixed top-0 left-0 h-full z-50 w-[280px] bg-[#0B1120]/95 backdrop-blur-2xl border-r border-white/[0.08] flex flex-col justify-between transition-transform duration-300 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div>
          {/* Logo */}
          <div className="p-6 border-b border-white/[0.06]">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-[#0D47A1] via-[#2196F3] to-[#90CAF9] flex items-center justify-center shadow-lg shadow-[#2196F3]/30">
                <Shield className="w-5 h-5 text-white" />
              </div>
              <div>
                <h2 className="font-extrabold text-sm text-white tracking-wide">RoadGuardian AI</h2>
                <p className="text-[10px] text-[#94A3B8] font-mono">AI Platform v1.0</p>
              </div>
            </div>

            <div className="mt-4 px-3 py-1.5 rounded-lg bg-[#22C55E]/10 border border-[#22C55E]/20 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-[#22C55E] animate-ping" />
              <span className="text-[11px] font-semibold text-[#22C55E]">All Systems Operational</span>
            </div>
          </div>

          {/* Navigation */}
          <nav className="p-4 space-y-1">
            <span className="text-[10px] font-bold uppercase tracking-widest text-[#94A3B8] px-3 mb-2 block">
              Navigation
            </span>
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => { onTabChange(item.id); onClose?.(); }}
                  className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all duration-200 ${
                    isActive
                      ? 'bg-gradient-to-r from-[#0D47A1] to-[#2196F3] text-white shadow-lg shadow-[#2196F3]/30 border border-[#2196F3]/40'
                      : 'text-[#94A3B8] hover:bg-white/[0.05] hover:text-white'
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <Icon className={`w-4 h-4 ${isActive ? 'text-white' : 'text-[#94A3B8]'}`} />
                    <span>{item.label}</span>
                  </div>
                  {isActive && <ChevronRight className="w-4 h-4 opacity-70" />}
                </button>
              );
            })}
          </nav>
        </div>

        {/* System Health */}
        <div className="p-4 border-t border-white/[0.06] bg-[#050816]/60">
          <div className="mb-3 flex items-center justify-between">
            <span className="text-[10px] font-bold uppercase tracking-wider text-[#94A3B8]">System Health</span>
            <span className="w-2 h-2 rounded-full bg-[#22C55E]" />
          </div>

          <div className="space-y-1.5">
            {systemHealth.map((sh, i) => (
              <div key={i} className="flex justify-between items-center text-[11px]">
                <span className="text-[#94A3B8]">{sh.label}</span>
                <span className="font-mono font-bold text-[#22C55E]">{sh.ms}</span>
              </div>
            ))}
          </div>
        </div>
      </aside>
    </>
  );
}

/* Top Navbar */
export function TopNavbar({ activeTab, onMenuToggle, currentUser, onLogout, notifications = 3, onTabChange }) {
  const [darkMode, setDarkMode] = useState(true);

  return (
    <header className="sticky top-0 z-30 h-16 bg-[#050816]/85 backdrop-blur-xl border-b border-white/[0.08] px-6 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <button onClick={onMenuToggle} className="lg:hidden p-2 text-[#94A3B8] hover:text-white">
          <Menu className="w-5 h-5" />
        </button>

        <div className="flex items-center gap-2 text-xs font-medium">
          <span className="text-[#94A3B8]">RoadGuardian</span>
          <ChevronRight className="w-3.5 h-3.5 text-[#94A3B8]" />
          <span className="text-white font-bold capitalize">{activeTab}</span>
        </div>
      </div>

      {/* Search Bar */}
      <div className="hidden md:flex flex-1 max-w-md mx-8 items-center relative">
        <Search className="absolute left-3.5 w-4 h-4 text-[#94A3B8]" />
        <input
          type="text"
          placeholder="Search reports, engineers, work orders..."
          className="w-full pl-10 pr-12 py-2 bg-[#0B1120]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#2196F3] focus:ring-1 focus:ring-[#2196F3] transition-all"
        />
        <span className="absolute right-3 text-[10px] font-mono text-[#94A3B8] px-1.5 py-0.5 rounded bg-white/5 border border-white/10">⌘K</span>
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-3">
        <div className="px-3 py-1.5 rounded-full bg-[#22C55E]/10 border border-[#22C55E]/20 flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#22C55E] animate-ping" />
          <span className="text-[11px] font-mono font-bold text-[#22C55E]">LIVE</span>
        </div>

        <button
          onClick={() => setDarkMode(!darkMode)}
          className="p-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-[#94A3B8] hover:text-white transition-all"
        >
          {darkMode ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
        </button>

        <button className="relative p-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-[#94A3B8] hover:text-white transition-all">
          <Bell className="w-4 h-4" />
          <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-[#EF4444] text-white text-[9px] font-bold flex items-center justify-center border border-[#050816]">
            {notifications}
          </span>
        </button>

        {currentUser ? (
          <button onClick={onLogout} className="flex items-center gap-2 p-1.5 rounded-xl bg-white/[0.04] border border-white/10 text-xs font-semibold text-white">
            <div className="w-7 h-7 rounded-lg bg-gradient-to-r from-[#0D47A1] to-[#2196F3] flex items-center justify-center font-bold text-white">
              {currentUser.first_name?.[0] || 'U'}
            </div>
            <LogOut className="w-4 h-4 text-[#94A3B8]" />
          </button>
        ) : (
          <button
            onClick={() => onTabChange?.('auth')}
            className="flex items-center gap-2 px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-[#0D47A1] to-[#2196F3] text-white text-xs font-bold shadow-lg shadow-[#2196F3]/30 hover:opacity-95 transition-all"
          >
            <Lock className="w-3.5 h-3.5" />
            <span>Sign In</span>
          </button>
        )}
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="mt-12 py-6 px-8 border-t border-white/[0.08] bg-[#0B1120]/60 flex flex-col md:flex-row items-center justify-between text-xs text-[#94A3B8] gap-4">
      <div className="flex items-center gap-3">
        <span className="w-2 h-2 rounded-full bg-[#22C55E] animate-ping" />
        <span>FastAPI Core • Vision Inference • Multi-Agent Orchestrator • All Systems Operational</span>
      </div>
      <div className="flex items-center gap-4 font-mono">
        <span>RoadGuardian AI © 2026</span>
        <span className="px-2 py-0.5 rounded bg-[#22C55E]/10 border border-[#22C55E]/20 text-[#22C55E] text-[10px] font-bold">Production</span>
      </div>
    </footer>
  );
}
