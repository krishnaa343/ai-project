import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Download, ArrowRight, Table, AlertTriangle, MapPin, DollarSign } from 'lucide-react';
import api from '../services/api';

export default function ReportsPage() {
  const [investigations, setInvestigations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/investigations')
      .then((res) => {
        setInvestigations(res.data || []);
      })
      .catch((err) => console.error("Error loading investigations for reports:", err))
      .finally(() => setLoading(false));
  }, []);

  const apiBase = api.defaults.baseURL || 'http://127.0.0.1:8000/api/v1';

  const handleDownload = (id, endpoint) => {
    window.open(`${apiBase}/investigations/${id}/${endpoint}`, '_blank');
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6 pb-12">
      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">Feasibility Reports & Deliverables</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Executive-grade PDF reports, JSON datasets, and CSV registers generated from multi-agent synthesis.
        </p>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-nexus-secondary">Loading reports repository...</div>
      ) : investigations.length === 0 ? (
        <div className="bg-nexus-card border border-nexus-border rounded p-12 text-center max-w-md mx-auto">
          <div className="w-12 h-12 rounded-full bg-nexus-bg flex items-center justify-center mx-auto mb-3 text-nexus-secondary">
            <FileText size={20} />
          </div>
          <h3 className="font-semibold text-nexus-primary text-sm">No Investigations Found</h3>
          <p className="text-xs text-nexus-secondary mt-1 leading-relaxed">
            Create an investigation on the dashboard and execute multi-agent orchestration to generate feasibility reports.
          </p>
          <Link
            to="/investigations/new"
            className="inline-block mt-4 text-xs font-bold text-nexus-accent hover:underline"
          >
            Create New Investigation →
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {investigations.map((inv) => {
            const invId = inv.investigation_id || inv.id;
            const bInput = inv.business_input || {};
            const ideaName = bInput.idea_name || inv.business_name || "Investigation";
            const category = bInput.business_category || inv.business_category || "General";
            const location = bInput.target_location || inv.target_location || "Global";
            const capital = bInput.available_investment || inv.investment_budget || 0;
            const status = inv.status || inv.investigation_status || "PENDING";

            return (
              <div key={invId} className="bg-white border border-nexus-border rounded p-5 space-y-4 shadow-sm">
                <div className="flex justify-between items-start">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold uppercase tracking-wider text-nexus-secondary">
                        {category} • {location}
                      </span>
                      <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                        status === 'COMPLETED'
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          : 'bg-nexus-bg text-nexus-primary'
                      }`}>
                        {status}
                      </span>
                    </div>
                    <h3 className="text-base font-bold text-nexus-primary">{ideaName}</h3>
                    <p className="text-xs text-nexus-secondary">
                      Allocated Capital: ${Number(capital).toLocaleString()} USD • Created: {new Date(inv.created_at).toLocaleDateString()}
                    </p>
                  </div>

                  <Link
                    to={`/investigations/${invId}`}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-nexus-secondary hover:text-nexus-primary px-2 py-1"
                  >
                    View Details <ArrowRight size={13} />
                  </Link>
                </div>

                <div className="pt-3 border-t border-nexus-border flex flex-wrap items-center gap-2">
                  <button
                    onClick={() => handleDownload(invId, 'reports/download/pdf')}
                    className="inline-flex items-center gap-1.5 bg-nexus-primary text-white text-xs font-semibold px-3 py-1.5 rounded hover:bg-black transition-colors"
                  >
                    <Download size={13} />
                    Download PDF
                  </button>
                  <button
                    onClick={() => handleDownload(invId, 'reports/export/json')}
                    className="inline-flex items-center gap-1.5 bg-nexus-bg border border-nexus-border text-nexus-primary text-xs font-semibold px-3 py-1.5 rounded hover:bg-white transition-colors"
                  >
                    <FileText size={13} />
                    JSON
                  </button>
                  <button
                    onClick={() => handleDownload(invId, 'exports/financial.csv')}
                    className="inline-flex items-center gap-1.5 bg-nexus-bg border border-nexus-border text-nexus-primary text-xs font-semibold px-2.5 py-1.5 rounded hover:bg-white transition-colors"
                    title="Export Financial Feasibility Metrics to CSV"
                  >
                    <Table size={12} />
                    Financial CSV
                  </button>
                  <button
                    onClick={() => handleDownload(invId, 'exports/risks.csv')}
                    className="inline-flex items-center gap-1.5 bg-nexus-bg border border-nexus-border text-nexus-primary text-xs font-semibold px-2.5 py-1.5 rounded hover:bg-white transition-colors"
                    title="Export Consolidated Risk Register to CSV"
                  >
                    <Table size={12} />
                    Risks CSV
                  </button>
                  <button
                    onClick={() => handleDownload(invId, 'exports/roadmap.csv')}
                    className="inline-flex items-center gap-1.5 bg-nexus-bg border border-nexus-border text-nexus-primary text-xs font-semibold px-2.5 py-1.5 rounded hover:bg-white transition-colors"
                    title="Export Launch Roadmap Milestones to CSV"
                  >
                    <Table size={12} />
                    Roadmap CSV
                  </button>
                  <button
                    onClick={() => handleDownload(invId, 'exports/evidence.csv')}
                    className="inline-flex items-center gap-1.5 bg-nexus-bg border border-nexus-border text-nexus-primary text-xs font-semibold px-2.5 py-1.5 rounded hover:bg-white transition-colors"
                    title="Export External Intelligence Evidence to CSV"
                  >
                    <Table size={12} />
                    Evidence CSV
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
