import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Shield, Users, Activity, Wrench, Zap, BarChart3, Lock, LogOut,
  Bell, ChevronRight, Menu, X, Search, LayoutDashboard, FileText,
  Settings, HelpCircle, Moon, Sun, AlertTriangle, MapPin, Globe, ArrowRight, Sparkles, DollarSign
} from 'lucide-react';
import CitizenPortal from './components/CitizenPortal';
import AdminConsole from './components/AdminConsole';
import EngineerPortal from './components/EngineerPortal';
import AnalyticsView from './components/AnalyticsView';
import AIAgentsView from './components/AIAgentsView';
import AuthPages from './components/AuthPages';
import { Sidebar, TopNavbar, Footer, GlassCard, KpiCard } from './components/ui/DesignSystem';

/* ─── Animated Canvas Background ─────────────────────────────────────────── */
function AnimatedBackground() {
  const canvasRef = useRef(null);
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let raf, W, H, t = 0;

    const particles = Array.from({ length: 70 }, () => ({
      x: Math.random(), y: Math.random(),
      r: Math.random() * 1.2 + 0.2,
      vx: (Math.random() - 0.5) * 0.0002,
      vy: (Math.random() - 0.5) * 0.0002,
      alpha: Math.random() * 0.4 + 0.05,
    }));

    const nodes = Array.from({ length: 12 }, () => ({
      x: Math.random(), y: Math.random(),
      vx: (Math.random() - 0.5) * 0.00015,
      vy: (Math.random() - 0.5) * 0.00015,
    }));

    const resize = () => {
      W = canvas.width = window.innerWidth;
      H = canvas.height = window.innerHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    const draw = () => {
      ctx.clearRect(0, 0, W, H);

      // Deep Azure radial glow
      const bg = ctx.createRadialGradient(W * 0.5, H * 0.3, 0, W * 0.5, H * 0.3, W * 0.8);
      bg.addColorStop(0, 'rgba(13,71,161,0.08)');
      bg.addColorStop(0.5, 'rgba(33,150,243,0.04)');
      bg.addColorStop(1, 'transparent');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // Neural connection lines
      nodes.forEach(n => {
        n.x += n.vx; n.y += n.vy;
        if (n.x < 0 || n.x > 1) n.vx *= -1;
        if (n.y < 0 || n.y > 1) n.vy *= -1;
      });

      nodes.forEach((n, i) => {
        nodes.forEach((m, j) => {
          if (j <= i) return;
          const dx = (n.x - m.x) * W, dy = (n.y - m.y) * H;
          const d = Math.sqrt(dx * dx + dy * dy);
          if (d < W * 0.2) {
            ctx.globalAlpha = (1 - d / (W * 0.2)) * 0.15;
            ctx.strokeStyle = '#2196F3';
            ctx.lineWidth = 0.5;
            ctx.beginPath();
            ctx.moveTo(n.x * W, n.y * H);
            ctx.lineTo(m.x * W, m.y * H);
            ctx.stroke();
          }
        });
        ctx.globalAlpha = 0.2 + 0.15 * Math.sin(t * 0.015 + i);
        ctx.fillStyle = i % 3 === 0 ? '#0D47A1' : '#2196F3';
        ctx.beginPath();
        ctx.arc(n.x * W, n.y * H, 1.5, 0, Math.PI * 2);
        ctx.fill();
      });

      // Floating dust particles
      particles.forEach(p => {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0) p.x = 1; if (p.x > 1) p.x = 0;
        if (p.y < 0) p.y = 1; if (p.y > 1) p.y = 0;
        ctx.globalAlpha = p.alpha * (0.5 + 0.5 * Math.sin(t * 0.01));
        ctx.fillStyle = '#90CAF9';
        ctx.beginPath();
        ctx.arc(p.x * W, p.y * H, p.r, 0, Math.PI * 2);
        ctx.fill();
      });

      ctx.globalAlpha = 1;
      t++;
      raf = requestAnimationFrame(draw);
    };
    draw();
    return () => { cancelAnimationFrame(raf); window.removeEventListener('resize', resize); };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      style={{ position: 'fixed', inset: 0, zIndex: 0, pointerEvents: 'none', opacity: 0.9 }}
    />
  );
}

/* ─── Dashboard Home View (Large Hero & Animated Stats) ─────────────────── */
function DashboardHome({ onNavigate }) {
  const pipelineSteps = [
    { label: 'Citizen', desc: 'Photo / Video Evidence', icon: Users, color: '#2196F3' },
    { label: 'Vision Agent', desc: 'YOLOv11 Defect Scan', icon: Zap, color: '#3B82F6' },
    { label: 'Geo Agent', desc: 'EXIF GPS Clustering', icon: MapPin, color: '#22C55E' },
    { label: 'Severity Risk', desc: 'Multi-Factor Triage', icon: AlertTriangle, color: '#EF4444' },
    { label: 'Budget Agent', desc: 'Fund Verification', icon: DollarSign, color: '#F59E0B' },
    { label: 'Crew Dispatch', desc: 'Routing Optimizer', icon: Activity, color: '#7C3AED' },
    { label: 'Field Engineer', desc: 'Repair & QA Closure', icon: Wrench, color: '#06B6D4' },
  ];

  return (
    <div className="space-y-8">
      {/* 2-Column Hero Card */}
      <GlassCard className="p-8 lg:p-10 relative overflow-hidden" glow={true}>
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center relative z-10">
          
          {/* Left Column: Headline & Action Buttons */}
          <div className="lg:col-span-7 space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#2196F3]/15 border border-[#2196F3]/30 text-xs font-bold text-[#90CAF9]">
              <Sparkles className="w-3.5 h-3.5" />
              Azure-Class Municipal AI Platform
            </div>

            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black text-white leading-tight tracking-tight">
              Municipal Infrastructure Intelligence
            </h1>
            <p className="text-base font-bold text-[#90CAF9]">
              Detect • Prioritize • Repair • Protect
            </p>
            <p className="text-xs sm:text-sm text-[#94A3B8] leading-relaxed max-w-2xl">
              AI powered monitoring for smart cities. Realtime computer vision, automated risk triage, and crew routing for modern urban operations.
            </p>

            <div className="flex flex-wrap items-center gap-4 pt-4">
              <motion.button
                whileHover={{ scale: 1.03, boxShadow: '0 0 25px rgba(33,150,243,0.5)' }}
                whileTap={{ scale: 0.97 }}
                onClick={() => onNavigate('citizen')}
                className="px-6 py-3.5 bg-gradient-to-r from-[#0D47A1] via-[#1565C0] to-[#2196F3] text-white text-xs font-bold rounded-xl shadow-lg shadow-[#2196F3]/30 transition-all flex items-center gap-2"
              >
                <AlertTriangle className="w-4 h-4" />
                Report Hazard
              </motion.button>
              <motion.button
                whileHover={{ scale: 1.03 }}
                whileTap={{ scale: 0.97 }}
                onClick={() => onNavigate('admin')}
                className="px-6 py-3.5 bg-white/[0.06] hover:bg-white/10 border border-white/10 text-white text-xs font-bold rounded-xl transition-all flex items-center gap-2"
              >
                <Activity className="w-4 h-4 text-[#2196F3]" />
                View Dashboard
              </motion.button>
            </div>
          </div>

          {/* Right Column: Smart City Radar Graphic & Live GIS Telemetry Preview */}
          <div className="lg:col-span-5 relative">
            <div className="relative h-64 rounded-2xl bg-[#050816] border border-white/10 overflow-hidden flex flex-col items-center justify-center p-4">
              {/* Radar pulse rings */}
              <div className="absolute inset-0 opacity-20 bg-[radial-gradient(#2196F3_1px,transparent_1px)] [background-size:20px_20px]" />
              <div className="absolute w-40 h-40 rounded-full border border-[#2196F3]/30 animate-ping" />
              <div className="absolute w-60 h-60 rounded-full border border-[#2196F3]/15" />

              {/* City Skyline Silhouette */}
              <svg className="w-full h-24 text-white/10 mb-4 relative z-10" viewBox="0 0 500 120" fill="currentColor">
                <path d="M0,120 L0,80 L20,80 L20,60 L40,60 L40,80 L60,80 L60,40 L90,40 L90,80 L110,80 L110,30 L140,30 L140,80 L160,80 L160,20 L190,20 L190,80 L210,80 L210,50 L250,50 L250,80 L280,80 L280,35 L320,35 L320,80 L350,80 L350,15 L390,15 L390,80 L420,80 L420,45 L460,45 L460,80 L500,80 L500,120 Z" />
              </svg>

              {/* Live Status Overlay Badges */}
              <div className="relative z-20 flex flex-col items-center gap-2">
                <div className="px-3 py-1 rounded-full bg-[#22C55E]/15 border border-[#22C55E]/30 text-[11px] font-mono font-bold text-[#22C55E] flex items-center gap-1.5 shadow-md">
                  <span className="w-2 h-2 rounded-full bg-[#22C55E] animate-ping" />
                  GIS Telemetry Radar Active
                </div>
                <div className="text-[10px] text-[#94A3B8] font-mono">
                  Anna Salai • Ward 4 • Chennai Corridor
                </div>
              </div>
            </div>
          </div>

        </div>
      </GlassCard>

      {/* Animated Statistics Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <KpiCard title="Roads Monitored" value={4850} suffix=" km" change="↑ 12% expanding coverage" color="#2196F3" icon={Globe} />
        <KpiCard title="Hazards Detected" value={12490} change="96.4% vision accuracy" color="#EF4444" icon={AlertTriangle} />
        <KpiCard title="Cities Connected" value={14} change="Smart Municipal Network" color="#22C55E" icon={MapPin} />
        <KpiCard title="Engineers Active" value={340} change="Active Shift Crews" color="#F59E0B" icon={Wrench} />
      </div>

      {/* Live AI Processing Pipeline Section */}
      <GlassCard className="p-6">
        <div className="flex items-center justify-between mb-6 pb-3 border-b border-white/[0.06]">
          <div>
            <h3 className="text-base font-bold text-white flex items-center gap-2">
              <Zap className="w-4 h-4 text-[#2196F3]" /> Live AI Agent Processing Pipeline
            </h3>
            <p className="text-xs text-[#94A3B8] mt-0.5">Automated 7-stage hazard triage &amp; dispatch workflow</p>
          </div>
          <span className="px-2.5 py-1 rounded-full bg-[#22C55E]/10 border border-[#22C55E]/20 text-[10px] font-mono font-bold text-[#22C55E]">
            100% Automated
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-7 gap-3 relative">
          {pipelineSteps.map((step, idx) => {
            const StepIcon = step.icon;
            return (
              <div key={step.label} className="relative">
                <div className="p-3.5 rounded-xl bg-[#050816] border border-white/10 flex flex-col items-center text-center space-y-2 hover:border-[#2196F3]/50 transition-all group">
                  <div className="w-9 h-9 rounded-xl flex items-center justify-center transition-transform group-hover:scale-110" style={{ background: `${step.color}18`, border: `1px solid ${step.color}35` }}>
                    <StepIcon className="w-4 h-4" style={{ color: step.color }} />
                  </div>
                  <div>
                    <div className="text-xs font-bold text-white">{step.label}</div>
                    <div className="text-[10px] text-[#94A3B8] mt-0.5 font-medium">{step.desc}</div>
                  </div>
                </div>

                {idx < pipelineSteps.length - 1 && (
                  <div className="hidden lg:block absolute -right-2 top-1/2 -translate-y-1/2 z-20 text-white/20">
                    →
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </GlassCard>

      {/* Quick Navigation Terminals */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {[
          { id: 'citizen', title: 'Citizen Portal', desc: 'Submit defect photos/videos and track complaint pipeline.', icon: Users, color: '#2196F3' },
          { id: 'admin', title: 'Operations Console', desc: 'Manage automated triage queue & AI crew dispatch.', icon: Activity, color: '#7C3AED' },
          { id: 'engineer', title: 'Engineer Field', desc: 'View assigned work orders & submit post-repair QA proof.', icon: Wrench, color: '#22C55E' },
        ].map((c) => {
          const CIcon = c.icon;
          return (
            <GlassCard key={c.id} onClick={() => onNavigate(c.id)} className="p-6 cursor-pointer" hover={true}>
              <div className="w-12 h-12 rounded-xl flex items-center justify-center mb-4" style={{ background: `${c.color}18`, border: `1px solid ${c.color}35` }}>
                <CIcon className="w-6 h-6" style={{ color: c.color }} />
              </div>
              <h3 className="text-base font-bold text-white mb-1">{c.title}</h3>
              <p className="text-xs text-[#94A3B8] leading-relaxed mb-4">{c.desc}</p>
              <div className="flex items-center gap-1 text-xs font-bold text-[#2196F3]">
                Access Terminal <ArrowRight className="w-3.5 h-3.5" />
              </div>
            </GlassCard>
          );
        })}
      </div>
    </div>
  );
}

/* ─── Main Root App Component ───────────────────────────────────────────── */
export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);

  const handleLoginSuccess = (user, role) => {
    setCurrentUser(user);
    if (role === 'admin') setActiveTab('admin');
    else if (role === 'engineer') setActiveTab('engineer');
    else setActiveTab('citizen');
  };

  const handleLogout = () => {
    setCurrentUser(null);
    setActiveTab('dashboard');
  };

  return (
    <div className="min-h-screen bg-[#050816] text-[#F8FAFC] flex font-sans relative overflow-hidden">
      <AnimatedBackground />

      {/* Sidebar */}
      <Sidebar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        sidebarOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col lg:pl-[280px] min-h-screen w-full relative z-10">
        <TopNavbar
          activeTab={activeTab}
          onMenuToggle={() => setSidebarOpen(!sidebarOpen)}
          currentUser={currentUser}
          onLogout={handleLogout}
          onTabChange={setActiveTab}
        />

        <main className="flex-1 p-6 md:p-8 max-w-7xl w-full mx-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.25, ease: 'easeOut' }}
            >
              {activeTab === 'dashboard' && <DashboardHome onNavigate={setActiveTab} />}
              {activeTab === 'citizen'   && <CitizenPortal />}
              {activeTab === 'admin'     && <AdminConsole />}
              {activeTab === 'engineer'  && <EngineerPortal />}
              {activeTab === 'agents'    && <AIAgentsView />}
              {activeTab === 'analytics' && <AnalyticsView />}
              {activeTab === 'reports'   && <AdminConsole />}
              {activeTab === 'settings'  && <AdminConsole />}
              {activeTab === 'auth'      && <AuthPages onLoginSuccess={handleLoginSuccess} />}
            </motion.div>
          </AnimatePresence>
        </main>

        {/* Global Footer */}
        <Footer />
      </div>
    </div>
  );
}
