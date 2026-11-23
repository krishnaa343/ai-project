import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Download, ShieldCheck, ArrowRight, Clock, Award } from 'lucide-react';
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

  const handleDownloadPdf = (id, name) => {
    window.open(`http://127.0.0.1:8000/api/v1/investigations/${id}/reports/download/pdf`, '_blank');
  };

  const handleExportJson = (id) => {
    window.open(`http://127.0.0.1:8000/api/v1/investigations/${id}/reports/export/json`, '_blank');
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
          {investigations.map((inv) => (
            <div key={inv.id} className="bg-white border border-nexus-border rounded p-5 flex justify-between items-center shadow-sm">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-nexus-secondary">
                    {inv.business_category} • {inv.target_location}
                  </span>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-nexus-bg text-nexus-primary font-semibold">
                    {inv.status}
                  </span>
                </div>
                <h3 className="text-base font-bold text-nexus-primary">{inv.business_name}</h3>
                <p className="text-xs text-nexus-secondary">
                  Allocated Capital: ${Number(inv.investment_budget).toLocaleString()} USD • Created: {new Date(inv.created_at).toLocaleDateString()}
                </p>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleDownloadPdf(inv.id, inv.business_name)}
                  className="inline-flex items-center gap-1.5 bg-nexus-primary text-white text-xs font-semibold px-3 py-2 rounded hover:bg-black transition-colors"
                >
                  <Download size={13} />
                  Download PDF
                </button>
                <button
                  onClick={() => handleExportJson(inv.id)}
                  className="inline-flex items-center gap-1.5 bg-nexus-bg border border-nexus-border text-nexus-primary text-xs font-semibold px-3 py-2 rounded hover:bg-white transition-colors"
                >
                  <FileText size={13} />
                  JSON
                </button>
                <Link
                  to={`/investigations/${inv.id}`}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-nexus-secondary hover:text-nexus-primary px-2 py-2"
                >
                  View Details <ArrowRight size={13} />
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
