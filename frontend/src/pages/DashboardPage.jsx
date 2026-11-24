import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PlusCircle, Cpu, Clock, CheckCircle2, AlertCircle } from 'lucide-react';
import api from '../services/api';

export default function DashboardPage() {
  const [investigations, setInvestigations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [aiStatus, setAiStatus] = useState(null);
  const [researchStatus, setResearchStatus] = useState(null);

  useEffect(() => {
    api.get('/investigations')
      .then((res) => {
        setInvestigations(res.data);
      })
      .catch((err) => {
        console.error("Could not fetch investigations", err);
      })
      .finally(() => setLoading(false));

    api.get('/ai/status')
      .then((res) => setAiStatus(res.data))
      .catch(() => {});

    api.get('/research/status')
      .then((res) => setResearchStatus(res.data))
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      {/* Header Banner */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">Business Intelligence Dashboard</h1>
          <p className="text-sm text-nexus-secondary mt-1">
            Orchestrated feasibility evaluation & strategic decision support
          </p>
        </div>
        <Link
          to="/investigations/new"
          className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded shadow-sm hover:bg-black transition-colors"
        >
          <PlusCircle size={14} />
          New Investigation
        </Link>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-nexus-card border border-nexus-border p-5 rounded">
          <span className="text-xs text-nexus-secondary uppercase tracking-wider font-semibold">Total Investigations</span>
          <p className="text-2xl font-bold text-nexus-primary mt-2">{investigations.length}</p>
        </div>

        <div className="bg-nexus-card border border-nexus-border p-5 rounded">
          <span className="text-xs text-nexus-secondary uppercase tracking-wider font-semibold">Specialist Agents</span>
          <p className="text-2xl font-bold text-nexus-primary mt-2">4 Active</p>
        </div>

        <div className="bg-nexus-card border border-nexus-border p-5 rounded">
          <span className="text-xs text-nexus-secondary uppercase tracking-wider font-semibold">Orchestrator Engine</span>
          <p className="text-2xl font-bold text-nexus-primary mt-2">LangGraph</p>
        </div>

        <div className="bg-nexus-card border border-nexus-border p-5 rounded">
          <span className="text-xs text-nexus-secondary uppercase tracking-wider font-semibold">AI Infrastructure</span>
          <p className="text-2xl font-bold text-nexus-accent mt-2">
            {aiStatus ? (aiStatus.is_mock ? 'Mock Engine' : aiStatus.configured_provider.toUpperCase()) : 'Active'}
          </p>
          <span className="text-[10px] text-nexus-secondary mt-0.5 block">
            Search: {researchStatus ? (researchStatus.is_mock ? 'Deterministic' : 'Tavily Live') : 'Ready'}
          </span>
        </div>
      </div>

      {/* Investigations Table / Empty State */}
      <div className="bg-nexus-card border border-nexus-border rounded overflow-hidden">
        <div className="px-6 py-4 border-b border-nexus-border flex justify-between items-center">
          <h2 className="text-sm font-semibold text-nexus-primary uppercase tracking-wide">
            Recent Feasibility Investigations
          </h2>
          <span className="text-xs text-nexus-secondary">Live data feed</span>
        </div>

        {loading ? (
          <div className="p-12 text-center text-sm text-nexus-secondary">Loading investigations...</div>
        ) : investigations.length === 0 ? (
          <div className="p-12 text-center max-w-sm mx-auto">
            <div className="w-12 h-12 rounded-full bg-nexus-bg flex items-center justify-center mx-auto mb-3 text-nexus-secondary">
              <Clock size={20} />
            </div>
            <h3 className="font-semibold text-nexus-primary text-sm">No Investigations Recorded Yet</h3>
            <p className="text-xs text-nexus-secondary mt-1">
              Start your first multi-agent business opportunity evaluation by submitting an idea proposal.
            </p>
            <Link
              to="/investigations/new"
              className="mt-4 inline-block bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded hover:bg-black transition-colors"
            >
              Start Investigation
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-nexus-border">
            {investigations.map((item) => (
              <div key={item.investigation_id} className="p-4 flex items-center justify-between hover:bg-nexus-bg transition-colors">
                <div>
                  <h4 className="font-semibold text-sm text-nexus-primary">{item.business_input.idea_name}</h4>
                  <p className="text-xs text-nexus-secondary mt-0.5">
                    {item.business_input.target_location} • Category: {item.business_input.business_category} • Scale: {item.business_input.expected_scale}
                  </p>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-xs px-2.5 py-1 rounded bg-[#EAEAEA] text-nexus-primary font-medium">
                    {item.status}
                  </span>
                  <Link
                    to={`/investigations/${item.investigation_id}`}
                    className="text-xs font-medium text-nexus-primary hover:underline"
                  >
                    View Details →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
