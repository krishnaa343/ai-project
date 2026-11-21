import React from 'react';
import { FileText, Download, ShieldCheck } from 'lucide-react';

export default function ReportsPage() {
  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">Feasibility Reports & Deliverables</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Synthesized reports compiled across Market, Competitor, Financial, and Operational intelligence.
        </p>
      </div>

      <div className="bg-nexus-card border border-nexus-border rounded p-12 text-center max-w-md mx-auto">
        <div className="w-12 h-12 rounded-full bg-nexus-bg flex items-center justify-center mx-auto mb-3 text-nexus-secondary">
          <FileText size={20} />
        </div>
        <h3 className="font-semibold text-nexus-primary text-sm">No Reports Generated Yet</h3>
        <p className="text-xs text-nexus-secondary mt-1 leading-relaxed">
          Comprehensive PDF and structured reports will appear here after multi-agent investigation cycles complete.
        </p>
        <span className="inline-block mt-4 text-[11px] text-nexus-secondary border border-nexus-border px-3 py-1 rounded bg-nexus-bg">
          ReportLab & PDF Engine Scheduled for Phase 5
        </span>
      </div>
    </div>
  );
}
