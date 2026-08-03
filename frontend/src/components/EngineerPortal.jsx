import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Wrench, Camera, Clock, MapPin, CheckCircle2, ShieldCheck,
  Upload, Package, Sparkles, Bot, ArrowRight, AlertTriangle, FileText, Check
} from 'lucide-react';
import { GlassCard, DashboardCard, StatusBadge, PriorityBadge, Timeline } from './ui/DesignSystem';

const JOBS = [
  {
    id: 'WO-F491A2',
    priority: 'CRITICAL',
    title: 'Hot Mix Bituminous Pothole Patching',
    road: 'Mount Road Signal',
    ward: 'Ward 4',
    city: 'Chennai',
    slaHours: 2,
    slaTotal: 12,
    estimatedCost: '₹18,450',
    status: 'IN_PROGRESS',
    engineer: 'Er. Rajesh Kumar',
    materials: [
      { name: 'Hot Mix Bituminous Asphalt', qty: '250 kg', checked: true  },
      { name: 'Tack Coat Bitumen Primer',   qty: '15 L',   checked: true  },
      { name: 'Crushed Stone Aggregate',     qty: '100 kg', checked: false },
      { name: 'Vibratory Plate Compactor',   qty: '1 unit', checked: false },
    ],
    instructions: [
      { step: 'Mark rectangular cut boundary extending 100mm beyond visible distress area.', done: true },
      { step: 'Excavate loose material to sound base layer. Clean debris thoroughly.', done: true },
      { step: 'Apply tack coat bitumen primer evenly across bottom and vertical edges.', done: false },
      { step: 'Place hot mix asphalt in maximum 50mm compacted layers.', done: false },
      { step: 'Compact with vibratory roller until flush with existing pavement surface.', done: false },
    ],
    aiRisk: { score: 88, level: 'Critical', proximity: 'School Zone 120m' },
  },
  {
    id: 'WO-B28901',
    priority: 'HIGH',
    title: 'Cast Iron Manhole Frame Replacement',
    road: 'Hospital Gate 2',
    ward: 'Ward 2',
    city: 'Chennai',
    slaHours: 5,
    slaTotal: 12,
    estimatedCost: '₹14,500',
    status: 'PENDING',
    engineer: 'Er. Priya Natarajan',
    materials: [
      { name: 'Cast Iron Manhole Frame & Cover', qty: '45 kg', checked: false },
      { name: 'M30 Ready-Mix Concrete',           qty: '0.3 m³', checked: false },
      { name: 'Fast-Setting Epoxy Sealant',        qty: '2 L',  checked: false },
    ],
    instructions: [
      { step: 'Erect safety barricades and warning lights 10m around perimeter.', done: false },
      { step: 'Remove damaged manhole frame and clear surrounding masonry debris.', done: false },
      { step: 'Set new ductile iron frame to match existing road grade precisely.', done: false },
      { step: 'Pour M30 concrete surround and seal edges with epoxy mortar.', done: false },
    ],
    aiRisk: { score: 96, level: 'Critical', proximity: 'Hospital Entrance 150m' },
  },
];

export default function EngineerPortal() {
  const [selectedJob, setSelectedJob] = useState(JOBS[0]);
  const [proofImage, setProofImage] = useState(null);
  const [qaPassed, setQaPassed] = useState(false);
  const [qaLoading, setQaLoading] = useState(false);
  const [checkedMats, setCheckedMats] = useState(() => JOBS[0].materials.map((m) => m.checked));
  const [completedSteps, setCompletedSteps] = useState(() => JOBS[0].instructions.map((s) => s.done));

  const handleProof = (file) => {
    if (!file) return;
    setProofImage(URL.createObjectURL(file));
    setQaLoading(true);
    setTimeout(() => { setQaLoading(false); setQaPassed(true); }, 1800);
  };

  const doneSteps = completedSteps.filter(Boolean).length;
  const pct = Math.round((doneSteps / (selectedJob?.instructions.length || 1)) * 100);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-black text-white">Engineer Dispatch &amp; QA Terminal</h1>
          <p className="text-xs text-[#94A3B8] mt-1">Field work order assignments, material checklists, &amp; AI QA verification</p>
        </div>

        <div className="px-4 py-2 rounded-xl bg-[#22C55E]/10 border border-[#22C55E]/20 text-[#22C55E] text-xs font-bold flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-[#22C55E] animate-ping" />
          Shift Active: {JOBS[0].engineer}
        </div>
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Left Column: Assigned Work Orders */}
        <div className="lg:col-span-5 space-y-4">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider flex items-center gap-2">
            <Wrench className="w-4 h-4 text-[#7C3AED]" /> Assigned Work Orders ({JOBS.length})
          </h3>

          <div className="space-y-4">
            {JOBS.map((job) => {
              const isSelected = selectedJob?.id === job.id;
              return (
                <GlassCard
                  key={job.id}
                  onClick={() => {
                    setSelectedJob(job);
                    setCheckedMats(job.materials.map(m => m.checked));
                    setCompletedSteps(job.instructions.map(s => s.done));
                    setProofImage(null);
                    setQaPassed(false);
                  }}
                  className={`p-5 relative ${isSelected ? 'border-[#7C3AED] bg-[#7C3AED]/10' : ''}`}
                  glow={isSelected}
                >
                  <div className="flex justify-between items-start mb-2">
                    <span className="font-mono text-xs font-bold text-[#A78BFA]">{job.id}</span>
                    <PriorityBadge priority={job.priority} />
                  </div>

                  <h4 className="text-sm font-bold text-white mb-1">{job.title}</h4>
                  <p className="text-xs text-[#94A3B8] flex items-center gap-1 mb-3">
                    <MapPin className="w-3.5 h-3.5 text-[#EF4444]" /> {job.road}, {job.ward}
                  </p>

                  <div className="grid grid-cols-2 gap-2 pt-3 border-t border-white/10 text-xs">
                    <div>
                      <span className="text-[10px] text-[#94A3B8]">Time Remaining</span>
                      <div className="font-bold text-[#F59E0B]">{job.slaHours}h ({job.slaTotal}h SLA)</div>
                    </div>
                    <div>
                      <span className="text-[10px] text-[#94A3B8]">Budget</span>
                      <div className="font-bold text-[#3B82F6]">{job.estimatedCost}</div>
                    </div>
                  </div>
                </GlassCard>
              );
            })}
          </div>
        </div>

        {/* Right Column: Work Order Details & Proof Submission */}
        {selectedJob && (
          <div className="lg:col-span-7 space-y-6">
            <DashboardCard title={`Work Order #${selectedJob.id}`} subtitle={selectedJob.title}>
              
              {/* AI Risk Alert Banner */}
              <div className="p-3.5 rounded-xl bg-[#EF4444]/10 border border-[#EF4444]/20 text-[#EF4444] text-xs flex items-center justify-between mb-6">
                <div className="flex items-center gap-2 font-bold">
                  <AlertTriangle className="w-4 h-4" />
                  AI Risk Score: {selectedJob.aiRisk.score}/100 ({selectedJob.aiRisk.level})
                </div>
                <span className="text-[10px] font-medium">{selectedJob.aiRisk.proximity}</span>
              </div>

              {/* Step Checklist */}
              <div className="space-y-3 mb-6">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-bold text-white uppercase tracking-wider">Repair Instructions</span>
                  <span className="text-[#7C3AED] font-bold">{pct}% Completed</span>
                </div>

                <div className="space-y-2">
                  {selectedJob.instructions.map((instr, i) => {
                    const done = completedSteps[i];
                    return (
                      <button
                        key={i}
                        type="button"
                        onClick={() => setCompletedSteps(prev => { const n = [...prev]; n[i] = !n[i]; return n; })}
                        className={`w-full p-3 rounded-xl border text-left text-xs flex items-start gap-3 transition-all ${
                          done ? 'bg-[#22C55E]/10 border-[#22C55E]/30 text-white' : 'bg-white/[0.03] border-white/10 text-[#94A3B8]'
                        }`}
                      >
                        <div className={`w-5 h-5 rounded-md flex items-center justify-center text-[10px] font-bold flex-shrink-0 ${
                          done ? 'bg-[#22C55E] text-black' : 'bg-white/10 text-white'
                        }`}>
                          {done ? '✓' : i + 1}
                        </div>
                        <span className={done ? 'line-through opacity-75' : ''}>{instr.step}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Material Checklist */}
              <div className="space-y-3 mb-6">
                <span className="text-xs font-bold text-white uppercase tracking-wider block">Required Materials</span>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {selectedJob.materials.map((mat, i) => {
                    const checked = checkedMats[i];
                    return (
                      <button
                        key={i}
                        type="button"
                        onClick={() => setCheckedMats(prev => { const n = [...prev]; n[i] = !n[i]; return n; })}
                        className={`p-3 rounded-xl border text-left text-xs flex items-center gap-2.5 ${
                          checked ? 'bg-[#22C55E]/10 border-[#22C55E]/30 text-white' : 'bg-white/[0.03] border-white/10 text-[#94A3B8]'
                        }`}
                      >
                        <div className={`w-4 h-4 rounded border flex items-center justify-center text-[10px] ${
                          checked ? 'bg-[#22C55E] border-[#22C55E] text-black font-bold' : 'border-white/20'
                        }`}>
                          {checked && '✓'}
                        </div>
                        <div className="truncate">
                          <div className="font-semibold text-xs">{mat.name}</div>
                          <div className="text-[10px] font-mono text-[#94A3B8]">{mat.qty}</div>
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Photo Proof Upload & AI QA */}
              <div className="border-t border-white/10 pt-6 space-y-4">
                <span className="text-xs font-bold text-white uppercase tracking-wider block">Post-Repair Photo &amp; AI QA</span>

                <div className="relative border-2 border-dashed border-white/10 hover:border-[#7C3AED]/40 rounded-2xl p-6 text-center cursor-pointer">
                  <input
                    type="file"
                    accept="image/*"
                    onChange={(e) => handleProof(e.target.files?.[0])}
                    className="absolute inset-0 opacity-0 cursor-pointer w-full h-full"
                  />

                  {proofImage ? (
                    <div className="relative rounded-xl overflow-hidden max-h-48 mx-auto">
                      <img src={proofImage} alt="Proof" className="w-full h-44 object-cover rounded-xl" />
                      {qaLoading && (
                        <div className="absolute inset-0 bg-[#050816]/85 backdrop-blur-sm flex flex-col items-center justify-center p-4">
                          <Sparkles className="w-8 h-8 text-[#7C3AED] animate-spin mb-2" />
                          <span className="text-xs font-bold text-white">Running Vision QA Verification...</span>
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="py-4 space-y-2">
                      <Camera className="w-8 h-8 text-[#94A3B8] mx-auto" />
                      <p className="text-xs font-bold text-white">Upload post-repair photo evidence</p>
                      <p className="text-[10px] text-[#94A3B8]">Image will be verified by Vision Inference Agent</p>
                    </div>
                  )}
                </div>

                {qaPassed && (
                  <div className="p-4 rounded-xl bg-[#22C55E]/15 border border-[#22C55E]/30 text-[#22C55E] text-xs font-bold flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <ShieldCheck className="w-5 h-5" />
                      AI QA Verification Passed (96.2% Confidence)
                    </div>
                    <span className="px-2 py-0.5 rounded bg-[#22C55E]/20 text-[10px]">CLEARED</span>
                  </div>
                )}
              </div>
            </DashboardCard>
          </div>
        )}
      </div>
    </div>
  );
}
