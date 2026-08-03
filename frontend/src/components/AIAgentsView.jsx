import React from 'react';
import { motion } from 'framer-motion';
import {
  Eye, MapPin, AlertTriangle, Calculator, FileText,
  Cpu, Truck, Bell, BarChart3, Zap, ShieldCheck
} from 'lucide-react';
import { GlassCard, AgentCard, MetricCard, DashboardCard } from './ui/DesignSystem';

const AGENTS = [
  {
    id: 'vision', name: 'Vision Inference Agent', category: 'Computer Vision',
    model: 'YOLOv11-x + SAM Segment Anything',
    icon: Eye, color: '#3B82F6', status: 'ACTIVE',
    cpu: '18.4%', memory: '2.4 GB', latency: '34ms', tasks: 14290, accuracy: '96.4%',
    desc: 'Realtime hazard detection & mask segmentation for 9 defect classes.',
  },
  {
    id: 'geo', name: 'Geo Intelligence Agent', category: 'GIS & Spatial AI',
    model: 'EXIF Parser + OpenStreetMap GIS',
    icon: MapPin, color: '#22C55E', status: 'ACTIVE',
    cpu: '4.2%', memory: '420 MB', latency: '18ms', tasks: 14285, accuracy: '99.1%',
    desc: 'Extracts EXIF GPS, reverse geocoding, & duplicate clustering.',
  },
  {
    id: 'severity', name: 'Severity & Risk Agent', category: 'Multi-Factor Risk Index',
    model: 'Agentic Infrastructure Risk Pipeline',
    icon: AlertTriangle, color: '#EF4444', status: 'ACTIVE',
    cpu: '8.1%', memory: '680 MB', latency: '12ms', tasks: 14280, accuracy: '94.8%',
    desc: 'Evaluates hazard size, traffic density, school/hospital proximity.',
  },
  {
    id: 'cost', name: 'Cost Estimation Agent', category: 'Material & Labor Economics',
    model: 'Municipal Cost Breakdown Engine',
    icon: Calculator, color: '#F59E0B', status: 'ACTIVE',
    cpu: '6.5%', memory: '512 MB', latency: '15ms', tasks: 14272, accuracy: '97.2%',
    desc: 'Estimates 9 cost drivers: Concrete, Asphalt, Paint, Steel, & Labor.',
  },
  {
    id: 'budget', name: 'Municipal Budget Agent', category: 'Fiscal Intelligence',
    model: 'LLM Document Reasoning Agent',
    icon: FileText, color: '#8B5CF6', status: 'ACTIVE',
    cpu: '11.0%', memory: '1.8 GB', latency: '45ms', tasks: 1240, accuracy: '99.5%',
    desc: 'Parses PDF budget documents & tracks department allocations.',
  },
  {
    id: 'ticket', name: 'Repair Ticket Agent', category: 'Work Order Automation',
    model: 'Auto Engineering Work Order Generator',
    icon: Cpu, color: '#06B6D4', status: 'ACTIVE',
    cpu: '5.4%', memory: '610 MB', latency: '22ms', tasks: 12490, accuracy: '98.9%',
    desc: 'Generates work orders, repair instructions, & material checklists.',
  },
  {
    id: 'dispatch', name: 'Dispatch AI Agent', category: 'Logistics Optimization',
    model: 'Crew Routing & Fleet Optimizer',
    icon: Truck, color: '#A855F7', status: 'ACTIVE',
    cpu: '9.2%', memory: '890 MB', latency: '28ms', tasks: 12480, accuracy: '96.7%',
    desc: 'Optimizes engineer assignment, vehicle allocation, & routing queues.',
  },
  {
    id: 'notification', name: 'Notification Agent', category: 'Omnichannel Communication',
    model: 'Email • SMS • WhatsApp • Push • In-App',
    icon: Bell, color: '#14B8A6', status: 'ACTIVE',
    cpu: '3.8%', memory: '380 MB', latency: '10ms', tasks: 45890, accuracy: '99.9%',
    desc: 'Dispatches realtime citizen & crew alerts across 5 channels.',
  },
  {
    id: 'analytics', name: 'Analytics AI Agent', category: 'Spatial Telemetry Intelligence',
    model: 'Ward Heatmap & Trend Engine',
    icon: BarChart3, color: '#38BDF8', status: 'ACTIVE',
    cpu: '7.6%', memory: '750 MB', latency: '16ms', tasks: 28940, accuracy: '98.1%',
    desc: 'Computes spatial heatmaps, engineer leaderboards, & trends.',
  },
];

export default function AIAgentsView() {
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-black text-white">AI Agent Operations</h1>
          <p className="text-xs text-[#94A3B8] mt-1">Realtime status, CPU/RAM telemetry, latency, and task counters across 9 agents.</p>
        </div>

        <div className="px-4 py-2 rounded-xl bg-[#22C55E]/10 border border-[#22C55E]/20 text-[#22C55E] text-xs font-bold flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-[#22C55E] animate-ping" />
          9 / 9 Microservices Online
        </div>
      </div>

      {/* Global Telemetry Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <MetricCard label="Total Tasks Executed" value={143167} color="#7C3AED" icon={Zap} />
        <MetricCard label="Avg Pipeline Latency" value="22ms" color="#22C55E" icon={ShieldCheck} />
        <MetricCard label="Vision Accuracy" value="96.4%" color="#3B82F6" icon={Eye} />
        <MetricCard label="Uptime SLA (30d)" value="99.94%" color="#F59E0B" icon={BarChart3} />
      </div>

      {/* Agent Cards Responsive Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {AGENTS.map((agent) => (
          <AgentCard key={agent.id} agent={agent} />
        ))}
      </div>
    </div>
  );
}
