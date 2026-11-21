import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Play, Cpu, CheckCircle2, AlertCircle, TrendingUp, Users, Compass, DollarSign, ExternalLink } from 'lucide-react';
import api from '../services/api';

export default function InvestigationDetailPage() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Agent 1 state
  const [marketReport, setMarketReport] = useState(null);
  const [marketStatus, setMarketStatus] = useState(null);
  const [runningAgent, setRunningAgent] = useState(false);

  const fetchDetails = () => {
    api.get(`/investigations/${id}`)
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));

    api.get(`/investigations/${id}/agents/market`)
      .then((res) => {
        setMarketStatus(res.data);
        if (res.data.has_generated_report) {
          api.get(`/investigations/${id}/agents/market/report`).then((rep) => setMarketReport(rep.data));
        }
      })
      .catch((err) => console.log("Agent 1 status not initialized yet", err));
  };

  useEffect(() => {
    fetchDetails();
  }, [id]);

  const handleRunAgent1 = async () => {
    setRunningAgent(true);
    try {
      const res = await api.post(`/investigations/${id}/agents/market/run`);
      setMarketReport(res.data);
      fetchDetails();
    } catch (err) {
      alert("Error executing Agent 1: " + err.message);
    } finally {
      setRunningAgent(false);
    }
  };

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
    <div className="max-w-5xl mx-auto space-y-6 pb-12">
      <Link to="/" className="inline-flex items-center gap-1.5 text-xs text-nexus-secondary hover:text-nexus-primary">
        <ArrowLeft size={14} /> Back to Dashboard
      </Link>

      <div className="flex items-center justify-between border-b border-nexus-border pb-4">
        <div>
          <span className="text-xs uppercase tracking-wider font-semibold text-nexus-secondary">
            Investigation Reference: {data.investigation_reference || data.investigation_id.slice(0, 8)}
          </span>
          <h1 className="text-2xl font-bold text-nexus-primary tracking-tight mt-1">{business_input.idea_name}</h1>
        </div>
        <span className="text-xs px-3 py-1 rounded bg-[#EAEAEA] text-nexus-primary font-semibold uppercase tracking-wider">
          {data.status}
        </span>
      </div>

      {/* Overview Metric Cards */}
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

      {/* AGENT 1: MARKET INTELLIGENCE SPECIALIST PANEL */}
      <div className="bg-nexus-card border border-nexus-border rounded p-6 space-y-6">
        <div className="flex items-center justify-between border-b border-nexus-border pb-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-nexus-primary text-white flex items-center justify-center font-bold text-xs">
              A1
            </div>
            <div>
              <h3 className="text-sm font-bold text-nexus-primary uppercase tracking-wide">
                Agent 1: Market & Customer Intelligence
              </h3>
              <p className="text-xs text-nexus-secondary">
                Lead: Main Developer • Core Question: "Is there a real market for this business?"
              </p>
            </div>
          </div>

          <button
            onClick={handleRunAgent1}
            disabled={runningAgent}
            className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded hover:bg-black transition-colors disabled:opacity-50"
          >
            <Play size={12} />
            {runningAgent ? "Running Research Pipeline..." : marketReport ? "Re-run Agent 1" : "Execute Market Agent"}
          </button>
        </div>

        {/* If Report Generated, Display Comprehensive Market Opportunity Report */}
        {marketReport ? (
          <div className="space-y-6">
            {/* Executive Summary */}
            <div className="p-4 bg-nexus-bg border border-nexus-border rounded space-y-2">
              <span className="text-[10px] font-bold uppercase tracking-wider text-nexus-secondary">Executive Assessment</span>
              <p className="text-xs text-nexus-primary leading-relaxed font-medium">{marketReport.executive_summary}</p>
              <div className="flex items-center gap-4 pt-1 text-xs text-nexus-secondary">
                <span>Opportunity Score: <strong className="text-nexus-primary">{(marketReport.overall_opportunity_score * 100).toFixed(0)}%</strong></span>
                <span>Confidence: <strong className="text-nexus-primary">{marketReport.confidence_rationale}</strong></span>
              </div>
            </div>

            {/* Market Sizing (TAM / SAM / SOM) */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3 flex items-center gap-2">
                <DollarSign size={14} className="text-nexus-accent" />
                Deterministic Market Sizing (TAM / SAM / SOM)
              </h4>
              <div className="grid grid-cols-3 gap-4">
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">TAM (Total Addressable)</span>
                  <p className="text-lg font-bold text-nexus-primary mt-1">
                    ${Number(marketReport.market_sizing.tam.value).toLocaleString()}
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">{marketReport.market_sizing.tam.formula}</p>
                </div>
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">SAM (Serviceable Available)</span>
                  <p className="text-lg font-bold text-nexus-primary mt-1">
                    ${Number(marketReport.market_sizing.sam.value).toLocaleString()}
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">{marketReport.market_sizing.sam.formula}</p>
                </div>
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">SOM (Serviceable Obtainable)</span>
                  <p className="text-lg font-bold text-emerald-600 mt-1">
                    ${Number(marketReport.market_sizing.som.value).toLocaleString()}
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">{marketReport.market_sizing.som.formula}</p>
                </div>
              </div>
            </div>

            {/* Customer Segments */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3 flex items-center gap-2">
                <Users size={14} className="text-nexus-accent" />
                Customer Segmentation & Target Audience
              </h4>
              <div className="grid grid-cols-2 gap-4">
                {marketReport.customer_segments.map((seg, i) => (
                  <div key={i} className="p-4 bg-white border border-nexus-border rounded space-y-2">
                    <span className="text-xs font-bold text-nexus-primary block">{seg.segment_name}</span>
                    <p className="text-xs text-nexus-secondary">{seg.description}</p>
                    <div className="text-[11px] text-nexus-primary pt-1">
                      <strong>Core Needs:</strong> {seg.core_needs.join(", ")}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Evidence Register */}
            {marketReport.evidence_register && marketReport.evidence_register.length > 0 && (
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-2 flex items-center gap-2">
                  <Compass size={14} className="text-nexus-accent" />
                  Traceable Evidence Register ({marketReport.evidence_register.length} sources)
                </h4>
                <div className="space-y-1.5 text-xs">
                  {marketReport.evidence_register.map((ev, i) => (
                    <div key={i} className="p-2.5 bg-nexus-bg rounded border border-nexus-border flex items-center justify-between">
                      <div>
                        <span className="font-semibold text-nexus-primary">{ev.source_title}</span>
                        <span className="text-[10px] text-nexus-secondary block">{ev.source_domain} • {ev.source_type}</span>
                      </div>
                      <a href={ev.source_url} target="_blank" rel="noreferrer" className="text-nexus-primary hover:underline text-[11px] flex items-center gap-1">
                        Source Link <ExternalLink size={10} />
                      </a>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="p-8 text-center bg-nexus-bg border border-dashed border-nexus-border rounded">
            <p className="text-xs text-nexus-secondary">
              Agent 1 has not generated a Market Opportunity Report for this venture yet.
            </p>
            <p className="text-[11px] text-nexus-secondary mt-1">
              Click "Execute Market Agent" above to run the 7-stage research pipeline.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
