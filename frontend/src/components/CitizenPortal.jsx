import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Camera, MapPin, Send, CheckCircle2, Search, Sparkles,
  Mic, Cpu, ShieldCheck, AlertTriangle, UploadCloud, RefreshCcw, Check, Clock
} from 'lucide-react';
import { GlassCard, DashboardCard, StatusBadge, PriorityBadge, Timeline } from './ui/DesignSystem';

const AI_STEPS = [
  { agent: 'Vision Agent',    model: 'YOLOv11-x + SAM',         color: '#3B82F6', icon: '👁️' },
  { agent: 'Geo Agent',       model: 'EXIF GPS + OpenStreetMap', color: '#22C55E', icon: '📍' },
  { agent: 'Severity Agent',  model: 'Risk Index Pipeline',      color: '#EF4444', icon: '⚠️' },
  { agent: 'Cost Agent',      model: 'Material Cost Estimator',  color: '#F59E0B', icon: '💰' },
  { agent: 'Dispatch Agent',  model: 'Crew Routing Optimizer',   color: '#8B5CF6', icon: '🚛' },
];

export default function CitizenPortal() {
  const [title,        setTitle]        = useState('');
  const [description,  setDescription]  = useState('');
  const [location,     setLocation]     = useState('Anna Salai, Ward 4, Chennai');
  const [previewUrl,   setPreviewUrl]   = useState(null);
  const [isVoice,      setIsVoice]      = useState(false);
  const [aiRunning,    setAiRunning]    = useState(false);
  const [aiStep,       setAiStep]       = useState(-1);
  const [submitted,    setSubmitted]    = useState(null);
  const [trackCode,    setTrackCode]    = useState('');
  const [trackedReport,setTrackedReport]= useState(null);
  const [isDragging,   setIsDragging]   = useState(false);

  /* ── helpers ── */
  const runAiPipeline = () => {
    setAiRunning(true);
    setAiStep(0);
    let step = 0;
    const iv = setInterval(() => {
      step++;
      if (step >= AI_STEPS.length) {
        clearInterval(iv);
        setTimeout(() => setAiRunning(false), 400);
      } else {
        setAiStep(step);
      }
    }, 700);
  };

  const handleFile = (file) => {
    if (!file) return;
    setPreviewUrl(URL.createObjectURL(file));
    runAiPipeline();
  };

  const handleDrop = (e) => {
    e.preventDefault(); setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setSubmitted({
      trackingCode: `RG-CHEN-${Math.floor(100000 + Math.random() * 900000)}`,
      title, location,
      aiCategory:   'Deep Pothole (Surface Area ~ 2.5 m²)',
      aiConfidence: '96.4%',
      severityScore: 88,
      riskLevel:    'CRITICAL',
      estimatedCost:'₹18,450 INR',
      assignedCrew: 'Zone 4 Emergency Asphalt Crew A',
    });
  };

  const handleTrack = (e) => {
    e.preventDefault();
    if (!trackCode) return;
    setTrackedReport({
      trackingCode: trackCode,
      title: 'Severe Surface Rutting near School Gate',
      assignedCrew: 'Zone 4 Emergency Asphalt Crew A',
      eta: '4 Hours',
      timeline: [
        { title: 'Report Submitted & Received',       time: '10:15 AM', completed: true  },
        { title: 'AI Vision & Geo Analysis Complete', time: '10:16 AM', completed: true  },
        { title: 'Work Order Generated (WO-492104)',  time: '10:30 AM', completed: true  },
        { title: 'Dispatch Crew En Route',             time: '11:00 AM', completed: true  },
        { title: 'Post-Repair QA Verification',       time: 'Pending',  completed: false },
      ],
    });
  };

  /* ── success state ── */
  if (submitted) return (
    <div className="flex items-center justify-center min-h-[60vh]">
      <GlassCard className="max-w-md w-full p-8 text-center" glow={true}>
        <div className="w-16 h-16 rounded-2xl bg-[#22C55E]/15 border border-[#22C55E]/30 text-[#22C55E] flex items-center justify-center mx-auto mb-5">
          <CheckCircle2 className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-black text-white">Hazard Report Dispatched</h2>
        <p className="text-[#94A3B8] text-xs mt-2">Submitted successfully to the 9-Agent AI Pipeline.</p>

        <div className="mt-5 p-4 rounded-xl bg-[#050816] border border-white/10">
          <div className="text-[10px] text-[#94A3B8] font-bold uppercase tracking-wider mb-1">Tracking Code</div>
          <div className="text-xl font-mono font-black text-[#22C55E]">{submitted.trackingCode}</div>
        </div>

        <div className="mt-5 grid grid-cols-2 gap-3 text-left text-xs">
          {[
            ['AI Category',    submitted.aiCategory,    '#94A3B8'],
            ['Risk Level',     `${submitted.riskLevel} (${submitted.severityScore}/100)`, '#EF4444'],
            ['Est. Cost',      submitted.estimatedCost, '#F59E0B'],
            ['Assigned Crew',  submitted.assignedCrew,  '#A78BFA'],
          ].map(([k, v, c]) => (
            <div key={k} className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06]">
              <div className="text-[10px] text-[#94A3B8] font-medium">{k}</div>
              <div className="font-bold text-[11px] mt-0.5" style={{ color: c }}>{v}</div>
            </div>
          ))}
        </div>

        <button
          className="w-full mt-6 py-3 bg-[#7C3AED] hover:bg-[#6D28D9] text-white text-xs font-bold rounded-xl shadow-lg transition-all flex items-center justify-center gap-2"
          onClick={() => { setSubmitted(null); setTitle(''); setDescription(''); setPreviewUrl(null); setAiStep(-1); }}
        >
          <RefreshCcw className="w-4 h-4" />
          Submit Another Report
        </button>
      </GlassCard>
    </div>
  );

  return (
    <div className="space-y-8">
      {/* Hero Banner */}
      <GlassCard className="p-6 md:p-8 relative overflow-hidden" glow={true}>
        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#7C3AED]/15 border border-[#7C3AED]/30 text-xs font-bold text-[#A78BFA] mb-4">
            <Sparkles className="w-3.5 h-3.5" />
            AI-Powered Municipal Infrastructure Defense
          </div>
          <h1 className="text-3xl md:text-4xl font-black text-white leading-tight">
            Citizen Hazard Reporting &amp; Telemetry Portal
          </h1>
          <p className="text-sm text-[#94A3B8] mt-2">
            Upload road defect evidence. Our multi-agent vision system extracts EXIF GPS, calculates severity, and dispatches repair crews automatically.
          </p>
        </div>
      </GlassCard>

      {/* Track Complaint Input Bar */}
      <GlassCard className="p-2">
        <form onSubmit={handleTrack} className="flex items-center gap-2">
          <div className="relative flex-1">
            <Search className="absolute left-3.5 top-3 w-4 h-4 text-[#94A3B8]" />
            <input
              type="text"
              placeholder="Track complaint by code: e.g. RG-CHEN-849201..."
              value={trackCode}
              onChange={(e) => setTrackCode(e.target.value)}
              className="w-full pl-10 pr-4 py-2.5 bg-transparent border-none text-xs text-white placeholder-[#94A3B8] focus:outline-none"
            />
          </div>
          <button type="submit" className="px-5 py-2.5 bg-[#7C3AED] hover:bg-[#6D28D9] text-white text-xs font-bold rounded-xl transition-all shadow-md">
            Track Status
          </button>
        </form>
      </GlassCard>

      {/* Tracking Result View */}
      {trackedReport && (
        <GlassCard className="p-6" glow={true}>
          <div className="flex items-start justify-between mb-4 border-b border-white/10 pb-4">
            <div>
              <span className="text-xs font-mono font-bold text-[#7C3AED]">{trackedReport.trackingCode}</span>
              <h3 className="text-base font-bold text-white mt-0.5">{trackedReport.title}</h3>
              <p className="text-xs text-[#94A3B8]">Assigned: {trackedReport.assignedCrew} • ETA: {trackedReport.eta}</p>
            </div>
            <button onClick={() => setTrackedReport(null)} className="text-[#94A3B8] hover:text-white">✕</button>
          </div>
          <Timeline items={trackedReport.timeline} />
        </GlassCard>
      )}

      {/* Main Upload & Form Grid */}
      <form onSubmit={handleSubmit} className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Left Column: Dropzone & AI Pipeline Visualizer */}
        <div className="lg:col-span-6 space-y-6">
          <DashboardCard title="1. Upload Photo / Video Evidence" subtitle="Drag and drop media with EXIF metadata">
            <div
              className={`relative border-2 border-dashed rounded-2xl p-6 text-center transition-all ${
                isDragging ? 'border-[#7C3AED] bg-[#7C3AED]/10' : 'border-white/10 hover:border-[#7C3AED]/40'
              }`}
              onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={handleDrop}
            >
              <input
                type="file"
                accept="image/*,video/*"
                onChange={(e) => handleFile(e.target.files?.[0])}
                className="absolute inset-0 opacity-0 cursor-pointer w-full h-full"
              />

              {previewUrl ? (
                <div className="relative rounded-xl overflow-hidden max-h-60">
                  <img src={previewUrl} alt="Hazard preview" className="w-full h-52 object-cover rounded-xl" />
                  {aiRunning && (
                    <div className="absolute inset-0 bg-[#050816]/85 backdrop-blur-md flex flex-col items-center justify-center p-4">
                      <Cpu className="w-8 h-8 text-[#7C3AED] animate-spin mb-3" />
                      <span className="text-xs font-mono font-bold text-[#A78BFA]">
                        {AI_STEPS[aiStep]?.icon} {AI_STEPS[aiStep]?.agent}
                      </span>
                      <span className="text-[10px] text-[#94A3B8] mt-1">{AI_STEPS[aiStep]?.model}</span>
                      <div className="w-48 bg-white/10 h-1.5 rounded-full mt-3 overflow-hidden">
                        <div
                          className="bg-gradient-to-r from-[#7C3AED] to-[#3B82F6] h-full transition-all duration-300"
                          style={{ width: `${((aiStep + 1) / AI_STEPS.length) * 100}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="py-6 space-y-3">
                  <div className="w-14 h-14 rounded-2xl bg-[#7C3AED]/10 border border-[#7C3AED]/20 flex items-center justify-center mx-auto">
                    <UploadCloud className="w-7 h-7 text-[#7C3AED]" />
                  </div>
                  <div>
                    <p className="text-sm font-bold text-white">Drag &amp; drop photo/video here</p>
                    <p className="text-xs text-[#94A3B8] mt-1">Supports JPG, PNG, MP4 up to 50MB</p>
                  </div>
                  <div className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 border border-white/10 text-xs font-semibold text-white">
                    <Camera className="w-3.5 h-3.5" /> Select File
                  </div>
                </div>
              )}
            </div>

            {/* GPS & Voice Controls */}
            <div className="grid grid-cols-2 gap-3 mt-4">
              <button
                type="button"
                onClick={() => setIsVoice(!isVoice)}
                className={`p-3 rounded-xl border text-xs font-semibold flex items-center justify-center gap-2 transition-all ${
                  isVoice
                    ? 'bg-[#EF4444]/10 border-[#EF4444]/30 text-[#EF4444]'
                    : 'bg-white/[0.03] border-white/10 text-[#94A3B8] hover:bg-white/[0.06]'
                }`}
              >
                <Mic className="w-4 h-4" />
                {isVoice ? 'Recording Audio...' : 'Record Voice Note'}
              </button>

              <div className="p-3 rounded-xl bg-[#22C55E]/10 border border-[#22C55E]/20 text-[#22C55E] text-xs font-semibold flex items-center gap-2">
                <MapPin className="w-4 h-4 flex-shrink-0" />
                <span className="truncate">{location}</span>
              </div>
            </div>

            {/* AI Microservice Execution Log */}
            {aiStep >= 0 && (
              <div className="mt-4 p-4 rounded-xl bg-[#050816]/70 border border-white/10 space-y-2">
                <span className="text-[10px] font-bold text-[#94A3B8] uppercase tracking-wider block mb-2">Live AI Agent Pipeline</span>
                {AI_STEPS.map((step, i) => {
                  const done = i < aiStep || (!aiRunning && aiStep === AI_STEPS.length - 1);
                  const active = i === aiStep && aiRunning;
                  return (
                    <div key={i} className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <span className={`w-4 h-4 rounded-full flex items-center justify-center text-[9px] font-bold ${
                          done ? 'bg-[#22C55E]/20 text-[#22C55E]' : active ? 'bg-[#7C3AED]/20 text-[#A78BFA]' : 'bg-white/5 text-[#94A3B8]'
                        }`}>
                          {done ? '✓' : i + 1}
                        </span>
                        <span className={done ? 'text-white font-medium' : active ? 'text-[#A78BFA] font-bold' : 'text-[#94A3B8]'}>
                          {step.agent}
                        </span>
                      </div>
                      <span className="text-[10px] font-mono text-[#94A3B8]">{step.model}</span>
                    </div>
                  );
                })}
              </div>
            )}
          </DashboardCard>
        </div>

        {/* Right Column: Form Details */}
        <div className="lg:col-span-6 space-y-6">
          <DashboardCard title="2. Hazard Metadata" subtitle="Provide report details for automated triage">
            <div className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#94A3B8] mb-1.5">Issue Title</label>
                <input
                  type="text"
                  placeholder="e.g. Deep crater pothole near school zone signal"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required
                  className="w-full px-3.5 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#7C3AED]"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#94A3B8] mb-1.5">Description &amp; Context</label>
                <textarea
                  rows={4}
                  placeholder="Describe dimensions, depth, waterlogging, or traffic obstruction..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  required
                  className="w-full px-3.5 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white placeholder-[#94A3B8] focus:outline-none focus:border-[#7C3AED] resize-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#94A3B8] mb-1.5">Location / Address</label>
                <input
                  type="text"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  className="w-full px-3.5 py-2.5 bg-[#050816]/80 border border-white/10 rounded-xl text-xs text-white focus:outline-none focus:border-[#7C3AED]"
                />
              </div>

              <div className="p-3.5 rounded-xl bg-[#7C3AED]/10 border border-[#7C3AED]/20 text-xs text-[#A78BFA] flex items-start gap-2.5">
                <Sparkles className="w-4 h-4 flex-shrink-0 mt-0.5" />
                <span>
                  The Master AI Orchestrator will run this report through Vision, Geo, Severity, Cost, Budget, and Dispatch agents automatically.
                </span>
              </div>

              <button
                type="submit"
                className="w-full py-3.5 bg-gradient-to-r from-[#7C3AED] to-[#3B82F6] text-white text-xs font-bold rounded-xl shadow-lg shadow-[#7C3AED]/30 flex items-center justify-center gap-2 hover:opacity-95 transition-all"
              >
                <Send className="w-4 h-4" />
                Dispatch Report to AI Pipeline
              </button>
            </div>
          </DashboardCard>
        </div>
      </form>

      {/* GIS Hazard Map Preview */}
      <DashboardCard title="Live GIS Hazard Telemetry Map" subtitle="Spatial defect clusters and severity markers">
        <div className="relative h-64 bg-[#050816] rounded-xl border border-white/10 overflow-hidden flex items-center justify-center">
          <div className="absolute inset-0 opacity-20 bg-[radial-gradient(#7C3AED_1px,transparent_1px)] [background-size:24px_24px]" />
          
          <div className="absolute top-[30%] left-[40%] flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#EF4444]/20 border border-[#EF4444]/40 text-xs font-bold text-[#EF4444] shadow-lg animate-bounce">
            🔴 Critical Pothole (Ward 4)
          </div>

          <div className="absolute top-[55%] left-[65%] flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#F59E0B]/20 border border-[#F59E0B]/40 text-xs font-bold text-[#F59E0B] shadow-lg">
            🟡 Missing Manhole (Ward 2)
          </div>

          <span className="text-xs font-mono text-[#94A3B8] absolute bottom-3 right-3 bg-[#0B1120] px-2.5 py-1 rounded-lg border border-white/10">
            GIS Telemetry Layer Active
          </span>
        </div>
      </DashboardCard>
    </div>
  );
}
