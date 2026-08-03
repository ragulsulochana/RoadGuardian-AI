import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Activity, AlertTriangle, Cpu, DollarSign, CheckCircle2,
  Sparkles, Check, MapPin, Clock, Users, Zap, Building2, ChevronRight
} from 'lucide-react';
import { GlassCard, DashboardCard, KpiCard, StatusBadge, PriorityBadge } from './ui/DesignSystem';

const PENDING_TICKETS = [
  {
    id: 'HZ-90412', trackingCode: 'RG-CHEN-849201',
    title: 'Deep Pothole & Crater near Bus Stop Signal',
    road: 'Anna Salai Main Corridor (Ward 4)',
    severity: 'CRITICAL', priorityScore: 88.5,
    estimatedCost: '₹18,450', suggestedCrew: 'Zone 4 Emergency Asphalt Crew A',
    suggestedVehicle: 'TRUCK-Z4-01 (Asphalt Patching Truck)', slaHours: 12,
    aiReasoning: 'Within 120m of School Zone. High commuter traffic density.',
  },
  {
    id: 'HZ-90415', trackingCode: 'RG-CHEN-849204',
    title: 'Missing Heavy Duty Manhole Cover',
    road: 'Hospital Entry Gate 2 (Ward 2)',
    severity: 'CRITICAL', priorityScore: 96.0,
    estimatedCost: '₹14,500', suggestedCrew: 'Zone 2 Concrete Patch Team B',
    suggestedVehicle: 'TRUCK-Z2-04 (Concrete Mixer Van)', slaHours: 12,
    aiReasoning: 'Emergency corridor risk: within 150m of Hospital Emergency Entrance.',
  },
  {
    id: 'HZ-90418', trackingCode: 'RG-CHEN-849208',
    title: 'Severe Surface Rutting & Longitudinal Cracks',
    road: 'T. Nagar Commercial Corridor (Ward 9)',
    severity: 'HIGH', priorityScore: 68.0,
    estimatedCost: '₹12,200', suggestedCrew: 'Zone 5 Utility Repair Squad',
    suggestedVehicle: 'TRUCK-Z5-02 (Heavy Compactor)', slaHours: 24,
    aiReasoning: 'High-speed arterial road with prior accident records on segment.',
  },
  {
    id: 'HZ-90421', trackingCode: 'RG-CHEN-849211',
    title: 'Waterlogged Road Surface with Sinkhole Risk',
    road: 'Velachery Bypass (Ward 11)',
    severity: 'HIGH', priorityScore: 73.2,
    estimatedCost: '₹21,800', suggestedCrew: 'Zone 7 Drainage & Civil Team',
    suggestedVehicle: 'TRUCK-Z7-03 (Excavator + Concrete Mixer)', slaHours: 18,
    aiReasoning: 'Monsoon-aggravated drainage failure. Active sinkhole risk detected by Vision AI.',
  },
];

export default function AdminConsole() {
  const [selectedTicket, setSelectedTicket] = useState(null);
  const [approvedIds,    setApprovedIds]    = useState(new Set());
  const [toast,          setToast]          = useState(null);

  const approve = (ticket) => {
    setApprovedIds((prev) => new Set([...prev, ticket.id]));
    setToast(`Work order dispatched for ${ticket.id}`);
    setTimeout(() => setToast(null), 3500);
  };

  const pendingCount = PENDING_TICKETS.filter((t) => !approvedIds.has(t.id)).length;

  return (
    <div className="space-y-8">
      {/* Toast Alert */}
      {toast && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0 }}
          className="p-4 rounded-xl bg-[#22C55E]/15 border border-[#22C55E]/30 text-[#22C55E] text-xs font-bold flex items-center gap-3 shadow-lg"
        >
          <CheckCircle2 className="w-5 h-5" />
          {toast}
        </motion.div>
      )}

      {/* KPI Cards Strip */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <KpiCard
          title="Active Hazard Cases"
          value={37}
          change="+14% triage velocity"
          subtext="Updated 2m ago"
          color="#7C3AED"
          icon={Activity}
        />
        <KpiCard
          title="Critical SLA Risks"
          value={pendingCount}
          change={`${pendingCount} cases due < 12h`}
          subtext="Immediate action needed"
          color="#EF4444"
          icon={AlertTriangle}
        />
        <KpiCard
          title="AI Triage Rate"
          value={96.8}
          suffix="%"
          change="Zero manual delay"
          subtext="Fully automated"
          color="#22C55E"
          icon={Cpu}
        />
        <KpiCard
          title="Budget Committed"
          value="₹3.57 Cr"
          change="59.5% allocated"
          subtext="FY2026 Municipal Fund"
          color="#F59E0B"
          icon={DollarSign}
        />
      </div>

      {/* Main Grid: Queue Table & Copilot Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Triage Queue Table */}
        <div className="lg:col-span-7">
          <DashboardCard title="High-Priority Triage Queue" subtitle="Sorted by AI Risk & Severity Score">
            <div className="divide-y divide-white/[0.06]">
              {PENDING_TICKETS.map((ticket) => {
                const isApproved = approvedIds.has(ticket.id);
                const isSelected = selectedTicket?.id === ticket.id;

                return (
                  <div
                    key={ticket.id}
                    onClick={() => setSelectedTicket(isSelected ? null : ticket)}
                    className={`p-4 rounded-xl transition-all cursor-pointer flex items-center gap-4 ${
                      isSelected ? 'bg-[#7C3AED]/15 border border-[#7C3AED]/30' : 'hover:bg-white/[0.03]'
                    }`}
                  >
                    {/* Score Badge */}
                    <div
                      className="w-12 h-12 rounded-xl border-2 flex items-center justify-center font-black text-sm flex-shrink-0"
                      style={{
                        borderColor: ticket.severity === 'CRITICAL' ? '#EF4444' : '#F59E0B',
                        background: ticket.severity === 'CRITICAL' ? 'rgba(239,68,68,0.1)' : 'rgba(245,158,11,0.1)',
                        color: ticket.severity === 'CRITICAL' ? '#EF4444' : '#F59E0B',
                      }}
                    >
                      {ticket.priorityScore}
                    </div>

                    {/* Details */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-mono text-[11px] font-bold text-[#A78BFA]">{ticket.id}</span>
                        <PriorityBadge priority={ticket.severity} />
                        {isApproved && <StatusBadge status="RESOLVED" />}
                      </div>
                      <h4 className="text-xs font-bold text-white truncate">{ticket.title}</h4>
                      <p className="text-[11px] text-[#94A3B8] flex items-center gap-1 mt-0.5 truncate">
                        <MapPin className="w-3.5 h-3.5 flex-shrink-0" />
                        {ticket.road}
                      </p>
                    </div>

                    {/* Actions */}
                    <div className="flex items-center gap-3 flex-shrink-0">
                      <div className="text-right hidden sm:block">
                        <div className="text-xs font-bold text-[#F59E0B]">{ticket.estimatedCost}</div>
                        <div className="text-[10px] text-[#94A3B8]">SLA: {ticket.slaHours}h</div>
                      </div>

                      {!isApproved ? (
                        <button
                          onClick={(e) => { e.stopPropagation(); approve(ticket); }}
                          className="px-3.5 py-1.5 bg-[#7C3AED] hover:bg-[#6D28D9] text-white text-xs font-bold rounded-lg shadow-md transition-all"
                        >
                          Approve
                        </button>
                      ) : (
                        <div className="w-7 h-7 rounded-full bg-[#22C55E]/20 text-[#22C55E] flex items-center justify-center">
                          <Check className="w-4 h-4" />
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </DashboardCard>
        </div>

        {/* AI Copilot Panel */}
        <div className="lg:col-span-5">
          <DashboardCard title="AI Copilot Recommendations" subtitle="Agentic Dispatch Intelligence" glow={true}>
            {selectedTicket ? (
              <div className="space-y-4">
                <div className="p-3.5 rounded-xl bg-[#050816] border border-white/10">
                  <span className="text-[10px] font-mono font-bold text-[#A78BFA]">{selectedTicket.id}</span>
                  <h4 className="text-xs font-bold text-white mt-0.5">{selectedTicket.title}</h4>
                  <p className="text-[11px] text-[#94A3B8] mt-1">{selectedTicket.aiReasoning}</p>
                </div>

                <div className="space-y-2">
                  {[
                    ['Recommended Crew', selectedTicket.suggestedCrew, '#22C55E'],
                    ['Fleet Vehicle', selectedTicket.suggestedVehicle, '#3B82F6'],
                    ['Estimated Budget', selectedTicket.estimatedCost, '#F59E0B'],
                    ['SLA Deadline', `${selectedTicket.slaHours} Hours`, '#EF4444'],
                  ].map(([k, v, c]) => (
                    <div key={k} className="p-3 rounded-xl bg-white/[0.03] border border-white/[0.06] flex justify-between items-center text-xs">
                      <span className="text-[#94A3B8] font-medium">{k}</span>
                      <span className="font-bold" style={{ color: c }}>{v}</span>
                    </div>
                  ))}
                </div>

                {!approvedIds.has(selectedTicket.id) ? (
                  <button
                    onClick={() => approve(selectedTicket)}
                    className="w-full py-3 bg-[#22C55E] hover:bg-[#16A34A] text-black text-xs font-black rounded-xl shadow-lg transition-all flex items-center justify-center gap-2"
                  >
                    <Check className="w-4 h-4" />
                    Confirm &amp; Dispatch Crew
                  </button>
                ) : (
                  <div className="p-3 rounded-xl bg-[#22C55E]/15 border border-[#22C55E]/30 text-[#22C55E] text-xs font-bold text-center flex items-center justify-center gap-2">
                    <CheckCircle2 className="w-4 h-4" />
                    Work Order Dispatched
                  </div>
                )}
              </div>
            ) : (
              <div className="py-12 text-center text-[#94A3B8] space-y-2">
                <Sparkles className="w-8 h-8 text-[#7C3AED] mx-auto animate-pulse" />
                <p className="text-xs font-medium">Select a ticket from the queue to view AI dispatch recommendations.</p>
              </div>
            )}
          </DashboardCard>
        </div>
      </div>
    </div>
  );
}
