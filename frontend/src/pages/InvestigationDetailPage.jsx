import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, Clock, ShieldAlert, Cpu } from 'lucide-react';
import api from '../services/api';

export default function InvestigationDetailPage() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.get(`/investigations/${id}`)
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="p-8 text-center text-sm text-nexus-secondary">Loading details...</div>;
  if (error || !data) {
    return (
      <div className="p-8 text-center max-w-md mx-auto">
        <h2 className="text-sm font-semibold text-red-600">Investigation Not Found</h2>
        <p className="text-xs text-nexus-secondary mt-1">{error || 'Record does not exist'}</p>
        <Link to="/" className="mt-4 inline-block text-xs text-nexus-primary underline">Back to Dashboard</Link>
      </div>
    );
  }

  const { business_input } = data;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <Link to="/" className="inline-flex items-center gap-1.5 text-xs text-nexus-secondary hover:text-nexus-primary">
        <ArrowLeft size={14} /> Back to Dashboard
      </Link>

      <div className="flex items-center justify-between border-b border-nexus-border pb-4">
        <div>
          <span className="text-xs uppercase tracking-wider font-semibold text-nexus-secondary">
            Investigation ID: {data.investigation_id.slice(0, 8)}...
          </span>
          <h1 className="text-2xl font-bold text-nexus-primary tracking-tight mt-1">{business_input.idea_name}</h1>
        </div>
        <span className="text-xs px-3 py-1 rounded bg-[#EAEAEA] text-nexus-primary font-semibold uppercase tracking-wider">
          {data.status}
        </span>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-nexus-card border border-nexus-border p-4 rounded">
          <span className="text-xs text-nexus-secondary uppercase font-semibold">Location</span>
          <p className="text-sm font-semibold text-nexus-primary mt-1">{business_input.target_location}</p>
        </div>
        <div className="bg-nexus-card border border-nexus-border p-4 rounded">
          <span className="text-xs text-nexus-secondary uppercase font-semibold">Target Capital</span>
          <p className="text-sm font-semibold text-nexus-primary mt-1">
            ${business_input.available_investment.toLocaleString()} USD
          </p>
        </div>
        <div className="bg-nexus-card border border-nexus-border p-4 rounded">
          <span className="text-xs text-nexus-secondary uppercase font-semibold">Scale & Category</span>
          <p className="text-sm font-semibold text-nexus-primary mt-1">
            {business_input.expected_scale} • {business_input.business_category}
          </p>
        </div>
      </div>

      {/* Concept Description */}
      <div className="bg-nexus-card border border-nexus-border p-5 rounded">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-nexus-primary mb-2">Venture Concept</h3>
        <p className="text-sm text-nexus-primary leading-relaxed">{business_input.description}</p>
      </div>

      {/* Agent Workflow Execution Status */}
      <div className="bg-nexus-card border border-nexus-border rounded p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-nexus-primary">
            Specialist Agent Coordination Pipeline
          </h3>
          <span className="text-xs text-nexus-secondary">Phase 1 Architecture Readiness</span>
        </div>

        <div className="space-y-3">
          {data.agents_assigned.map((agentId) => (
            <div key={agentId} className="flex items-center justify-between p-3 border border-nexus-border rounded bg-nexus-bg">
              <div className="flex items-center gap-3">
                <Cpu size={16} className="text-nexus-accent" />
                <div>
                  <h4 className="text-xs font-semibold text-nexus-primary uppercase tracking-wide">{agentId}</h4>
                  <p className="text-[11px] text-nexus-secondary">Awaiting LangGraph orchestration dispatch</p>
                </div>
              </div>
              <span className="text-[11px] px-2 py-0.5 rounded bg-white border border-nexus-border text-nexus-secondary font-medium">
                QUEUED
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
