import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Shield, Eye, EyeOff, Lock, User, Mail, Zap, CheckCircle2, Activity, Globe } from 'lucide-react';
import { GlassCard } from './ui/DesignSystem';

const ROLES = [
  { id: 'citizen',  label: 'Citizen',         icon: User,   color: '#2196F3', desc: 'Report hazards and track complaints.' },
  { id: 'engineer', label: 'Field Engineer',   icon: Zap,    color: '#22C55E', desc: 'Manage work orders & submit proof.' },
  { id: 'admin',    label: 'Ops Manager',      icon: Shield, color: '#0D47A1', desc: 'Full ops console & dispatch AI.' },
];

export default function AuthPages({ onLoginSuccess }) {
  const [mode, setMode] = useState('login');
  const [selectedRole, setSelectedRole] = useState('citizen');
  const [showPwd, setShowPwd] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    setError('');
    if (!email || !password) {
      setError('Email and password are required.');
      return;
    }

    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      onLoginSuccess({ first_name: firstName || (email.split('@')[0] || 'User'), email }, selectedRole);
    }, 1000);
  };

  const selectedRoleObj = ROLES.find((r) => r.id === selectedRole);

  return (
    <div className="min-h-[80vh] flex items-center justify-center p-2 md:p-6">
      <div className="w-full max-w-5xl grid grid-cols-1 lg:grid-cols-12 gap-8 items-center bg-[#0B1120]/60 border border-white/10 rounded-3xl p-6 lg:p-8 backdrop-blur-2xl shadow-2xl overflow-hidden relative">

        {/* Background Glowing Blue Orbs */}
        <div className="absolute -top-24 -left-24 w-72 h-72 bg-[#0D47A1]/30 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -right-24 w-72 h-72 bg-[#2196F3]/20 rounded-full blur-3xl pointer-events-none" />

        {/* LEFT COLUMN: Smart City Illustration, Road Network & Blue Glow Effects */}
        <div className="lg:col-span-6 space-y-6 flex flex-col justify-between h-full relative z-10 pr-0 lg:pr-6 border-b lg:border-b-0 lg:border-r border-white/10 pb-8 lg:pb-0">
          <div>
            <div className="flex items-center gap-3 mb-6">
              <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-[#0D47A1] via-[#2196F3] to-[#90CAF9] flex items-center justify-center shadow-lg shadow-[#2196F3]/30">
                <Shield className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-extrabold text-white tracking-wide">RoadGuardian AI</h1>
                <p className="text-xs text-[#94A3B8] font-mono">Municipal Infrastructure Intelligence</p>
              </div>
            </div>

            <h2 className="text-2xl lg:text-3xl font-black text-white leading-tight">
              Autonomous Smart City Infrastructure &amp; Triage Engine
            </h2>
            <p className="text-xs text-[#94A3B8] mt-3 leading-relaxed">
              Azure-class AI infrastructure monitoring platform. Detect defects, index geospatial risk, and route field crews automatically.
            </p>
          </div>

          {/* Smart City Illustration & Road Network View */}
          <div className="relative h-52 rounded-2xl bg-[#050816] border border-white/10 overflow-hidden flex flex-col items-center justify-end p-4 shadow-inner">
            <div className="absolute inset-0 opacity-25 bg-[radial-gradient(#2196F3_1px,transparent_1px)] [background-size:20px_20px]" />

            {/* Smart City Silhouette */}
            <svg className="w-full h-28 text-white/10 mb-6" viewBox="0 0 500 120" fill="currentColor">
              <path d="M0,120 L0,80 L20,80 L20,60 L40,60 L40,80 L60,80 L60,40 L90,40 L90,80 L110,80 L110,30 L140,30 L140,80 L160,80 L160,20 L190,20 L190,80 L210,80 L210,50 L250,50 L250,80 L280,80 L280,35 L320,35 L320,80 L350,80 L350,15 L390,15 L390,80 L420,80 L420,45 L460,45 L460,80 L500,80 L500,120 Z" />
            </svg>

            {/* Road Network Strips */}
            <div className="absolute bottom-0 w-full h-8 bg-[#0B1120] border-t border-white/10 flex items-center justify-around overflow-hidden">
              <motion.div
                animate={{ x: [-100, 400] }}
                transition={{ duration: 3, repeat: Infinity, ease: 'linear' }}
                className="w-16 h-1 bg-[#2196F3] rounded-full shadow-[0_0_12px_#2196F3]"
              />
              <motion.div
                animate={{ x: [-100, 400] }}
                transition={{ duration: 2.2, repeat: Infinity, ease: 'linear', delay: 0.7 }}
                className="w-20 h-1 bg-[#90CAF9] rounded-full shadow-[0_0_12px_#90CAF9]"
              />
            </div>

            <div className="absolute top-4 left-4 flex items-center gap-2 px-3 py-1 rounded-full bg-[#2196F3]/20 border border-[#2196F3]/40 text-[10px] font-bold text-[#90CAF9]">
              <Activity className="w-3 h-3 text-[#22C55E] animate-pulse" />
              All 9 AI Agents Operational
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3">
            {[
              { label: '96.4%', sub: 'Vision Accuracy' },
              { label: '34ms', sub: 'Pipeline Latency' },
              { label: '4,850+', sub: 'km Monitored' }
            ].map((st, i) => (
              <div key={i} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-2.5 text-center">
                <div className="text-sm font-black text-white">{st.label}</div>
                <div className="text-[10px] text-[#94A3B8] font-medium">{st.sub}</div>
              </div>
            ))}
          </div>
        </div>

        {/* RIGHT COLUMN: Glass Login Card */}
        <div className="lg:col-span-6 relative z-10">
          <GlassCard className="p-6 md:p-8" hover={false} glow={true}>
            <div className="text-center mb-6">
              <h3 className="text-xl font-black text-white">
                {mode === 'login' ? 'Sign In to Portal' : 'Register Account'}
              </h3>
              <p className="text-xs text-[#94A3B8] mt-1">
                Select your role to access customized telemetry &amp; tools
              </p>
            </div>

            {/* Role Selector */}
            <div className="mb-6">
              <label className="block text-[11px] font-bold text-[#94A3B8] uppercase tracking-wider mb-2">
                Select Portal Access Role
              </label>
              <div className="grid grid-cols-3 gap-2">
                {ROLES.map((role) => {
                  const RIcon = role.icon;
                  const isActive = selectedRole === role.id;
                  return (
                    <button
                      key={role.id}
                      type="button"
                      onClick={() => setSelectedRole(role.id)}
                      className={`p-3 rounded-xl flex flex-col items-center gap-1.5 transition-all text-center border ${
                        isActive
                          ? 'bg-[#2196F3]/20 border-[#2196F3] shadow-lg shadow-[#2196F3]/20 text-white'
                          : 'bg-white/[0.03] border-white/10 text-[#94A3B8] hover:bg-white/[0.06]'
                      }`}
                    >
                      <RIcon className="w-4 h-4" style={{ color: isActive ? role.color : '#94A3B8' }} />
                      <span className="text-[11px] font-bold leading-tight">{role.label}</span>
                    </button>
                  );
                })}
              </div>
              {selectedRoleObj && (
                <p className="text-[10px] text-[#94A3B8] mt-2 text-center font-medium">{selectedRoleObj.desc}</p>
              )}
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'register' && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-[#94A3B8] mb-1">First Name</label>
                    <input
                      type="text"
                      placeholder="Rajesh"
                      value={firstName}
                      onChange={(e) => setFirstName(e.target.value)}
                      className="w-full px-3.5 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#2196F3]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#94A3B8] mb-1">Last Name</label>
                    <input
                      type="text"
                      placeholder="Kumar"
                      value={lastName}
                      onChange={(e) => setLastName(e.target.value)}
                      className="w-full px-3.5 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#2196F3]"
                    />
                  </div>
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-[#94A3B8] mb-1">Email Address</label>
                <div className="relative">
                  <Mail className="absolute left-3.5 top-3 w-4 h-4 text-[#94A3B8]" />
                  <input
                    type="email"
                    placeholder="admin@roadguardian.ai"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    className="w-full pl-10 pr-3.5 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#2196F3]"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#94A3B8] mb-1">Password</label>
                <div className="relative">
                  <Lock className="absolute left-3.5 top-3 w-4 h-4 text-[#94A3B8]" />
                  <input
                    type={showPwd ? 'text' : 'password'}
                    placeholder="••••••••"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    className="w-full pl-10 pr-10 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#2196F3]"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPwd(!showPwd)}
                    className="absolute right-3.5 top-3 text-[#94A3B8] hover:text-white"
                  >
                    {showPwd ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              {/* Remember Me & Forgot Password */}
              <div className="flex items-center justify-between text-xs">
                <label className="flex items-center gap-2 cursor-pointer text-[#94A3B8]">
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                    className="rounded border-white/20 bg-white/5 text-[#2196F3] focus:ring-0"
                  />
                  <span>Remember me</span>
                </label>
                <button type="button" className="text-[#2196F3] font-semibold hover:underline">
                  Forgot password?
                </button>
              </div>

              {error && (
                <div className="p-3 rounded-xl text-xs font-semibold text-[#EF4444] bg-[#EF4444]/10 border border-[#EF4444]/20">
                  {error}
                </div>
              )}

              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                disabled={loading}
                className="w-full py-3.5 bg-gradient-to-r from-[#0D47A1] to-[#2196F3] text-white text-xs font-bold rounded-xl shadow-lg shadow-[#2196F3]/30 flex items-center justify-center gap-2 hover:opacity-95 transition-all"
              >
                {loading ? (
                  <span className="flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    Authenticating credentials...
                  </span>
                ) : (
                  <span className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4" />
                    {mode === 'login' ? 'Sign In' : 'Create Account'}
                  </span>
                )}
              </motion.button>
            </form>

            <div className="mt-6 text-center text-xs text-[#94A3B8]">
              {mode === 'login' ? "Don't have an account? " : 'Already registered? '}
              <button
                onClick={() => setMode(mode === 'login' ? 'register' : 'login')}
                className="font-bold text-[#2196F3] hover:underline ml-1"
              >
                {mode === 'login' ? 'Create Account' : 'Sign In'}
              </button>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
}
