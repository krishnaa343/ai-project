import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { 
  ArrowLeft, Play, Cpu, CheckCircle2, AlertCircle, TrendingUp, Users, Compass, 
  DollarSign, ExternalLink, ShieldAlert, Award, Crosshair, Target, BarChart3,
  Calculator, PieChart, Activity, Building, Truck, Briefcase, FileCheck, MapPin,
  Download, FileText, Table
} from 'lucide-react';
import api from '../services/api';

export default function InvestigationDetailPage() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Agent 1 state
  const [marketReport, setMarketReport] = useState(null);
  const [runningAgent1, setRunningAgent1] = useState(false);

  // Agent 2 state
  const [competitorReport, setCompetitorReport] = useState(null);
  const [runningAgent2, setRunningAgent2] = useState(false);

  // Agent 3 state
  const [financialReport, setFinancialReport] = useState(null);
  const [runningAgent3, setRunningAgent3] = useState(false);

  // Agent 4 state
  const [operationalReport, setOperationalReport] = useState(null);
  const [runningAgent4, setRunningAgent4] = useState(false);

  // Orchestrator State
  const [orchestratorReport, setOrchestratorReport] = useState(null);
  const [runningOrchestration, setRunningOrchestration] = useState(false);
  const [orchestrationStatus, setOrchestrationStatus] = useState(null);
  const [orchestrationMessages, setOrchestrationMessages] = useState([]);
  const [orchestrationConflicts, setOrchestrationConflicts] = useState([]);

  const fetchDetails = () => {
    api.get(`/investigations/${id}`)
      .then((res) => setData(res.data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));

    // Agent 1 status check
    api.get(`/investigations/${id}/agents/market`)
      .then((res) => {
        if (res.data.has_generated_report) {
          api.get(`/investigations/${id}/agents/market/report`).then((rep) => setMarketReport(rep.data));
        }
      })
      .catch(() => {});

    // Agent 2 status check
    api.get(`/investigations/${id}/agents/competitor`)
      .then((res) => {
        if (res.data.has_generated_report) {
          api.get(`/investigations/${id}/agents/competitor/report`).then((rep) => setCompetitorReport(rep.data));
        }
      })
      .catch(() => {});

    // Agent 3 status check
    api.get(`/investigations/${id}/agents/financial`)
      .then((res) => {
        if (res.data.has_generated_report) {
          api.get(`/investigations/${id}/agents/financial/report`).then((rep) => setFinancialReport(rep.data));
        }
      })
      .catch(() => {});

    // Agent 4 status check
    api.get(`/investigations/${id}/agents/operational`)
      .then((res) => {
        if (res.data.has_generated_report) {
          api.get(`/investigations/${id}/agents/operational/report`).then((rep) => setOperationalReport(rep.data));
        }
      })
      .catch(() => {});

    // Orchestration status & report check
    api.get(`/investigations/${id}/orchestrate/status`)
      .then((res) => {
        setOrchestrationStatus(res.data);
        if (res.data.has_completed) {
          api.get(`/investigations/${id}/orchestrate/report`).then((rep) => setOrchestratorReport(rep.data));
          api.get(`/investigations/${id}/orchestrate/messages`).then((rep) => setOrchestrationMessages(rep.data));
          api.get(`/investigations/${id}/orchestrate/conflicts`).then((rep) => setOrchestrationConflicts(rep.data));
        }
      })
      .catch(() => {});
  };

  useEffect(() => {
    fetchDetails();
  }, [id]);

  const handleRunAgent1 = async () => {
    setRunningAgent1(true);
    try {
      const res = await api.post(`/investigations/${id}/agents/market/run`);
      setMarketReport(res.data);
      fetchDetails();
    } catch (err) {
      alert("Error executing Agent 1: " + err.message);
    } finally {
      setRunningAgent1(false);
    }
  };

  const handleRunAgent2 = async () => {
    setRunningAgent2(true);
    try {
      const res = await api.post(`/investigations/${id}/agents/competitor/run`);
      setCompetitorReport(res.data);
      fetchDetails();
    } catch (err) {
      alert("Error executing Agent 2: " + err.message);
    } finally {
      setRunningAgent2(false);
    }
  };

  const handleRunAgent3 = async () => {
    setRunningAgent3(true);
    try {
      const res = await api.post(`/investigations/${id}/agents/financial/run`);
      setFinancialReport(res.data);
      fetchDetails();
    } catch (err) {
      alert("Error executing Agent 3: " + err.message);
    } finally {
      setRunningAgent3(false);
    }
  };

  const handleRunAgent4 = async () => {
    setRunningAgent4(true);
    try {
      const res = await api.post(`/investigations/${id}/agents/operational/run`);
      setOperationalReport(res.data);
      fetchDetails();
    } catch (err) {
      alert("Error executing Agent 4: " + err.message);
    } finally {
      setRunningAgent4(false);
    }
  };

  const handleRunOrchestration = async () => {
    setRunningOrchestration(true);
    try {
      const res = await api.post(`/investigations/${id}/orchestrate/run`);
      setOrchestratorReport(res.data);
      fetchDetails();
    } catch (err) {
      alert("Error during LangGraph multi-agent orchestration: " + err.message);
    } finally {
      setRunningOrchestration(false);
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

  const apiBase = api.defaults.baseURL || 'http://127.0.0.1:8000/api/v1';

  return (
    <div className="max-w-5xl mx-auto space-y-6 pb-12">
      <Link to="/" className="inline-flex items-center gap-1.5 text-xs text-nexus-secondary hover:text-nexus-primary">
        <ArrowLeft size={14} /> Back to Dashboard
      </Link>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-nexus-border pb-4 gap-4">
        <div>
          <span className="text-xs uppercase tracking-wider font-semibold text-nexus-secondary">
            Investigation Reference: {data.investigation_reference || data.investigation_id.slice(0, 8)}
          </span>
          <h1 className="text-2xl font-bold text-nexus-primary tracking-tight mt-1">{business_input.idea_name}</h1>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/reports/download/pdf`, '_blank')}
            className="inline-flex items-center gap-1.5 bg-nexus-primary text-white text-xs font-semibold px-3 py-1.5 rounded hover:bg-black transition-colors"
          >
            <Download size={13} /> Export PDF
          </button>
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/reports/export/json`, '_blank')}
            className="inline-flex items-center gap-1.5 bg-white border border-nexus-border text-nexus-primary text-xs font-semibold px-3 py-1.5 rounded hover:bg-nexus-bg transition-colors"
          >
            <FileText size={13} /> JSON
          </button>
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/exports/financial.csv`, '_blank')}
            className="inline-flex items-center gap-1 bg-white border border-nexus-border text-nexus-primary text-xs font-semibold px-2 py-1.5 rounded hover:bg-nexus-bg transition-colors"
            title="Export Financial Feasibility CSV"
          >
            <Table size={12} /> Financial CSV
          </button>
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/exports/risks.csv`, '_blank')}
            className="inline-flex items-center gap-1 bg-white border border-nexus-border text-nexus-primary text-xs font-semibold px-2 py-1.5 rounded hover:bg-nexus-bg transition-colors"
            title="Export Consolidated Risk Register CSV"
          >
            <Table size={12} /> Risks CSV
          </button>
          <span className="text-xs px-3 py-1 rounded bg-[#EAEAEA] text-nexus-primary font-semibold uppercase tracking-wider">
            {data.status}
          </span>
        </div>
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

      {/* LANGGRAPH MULTI-AGENT SYNTHESIS & ORCHESTRATION PANEL */}
      <div className="bg-white border-2 border-nexus-accent/40 rounded p-6 space-y-6 shadow-sm">
        <div className="flex items-center justify-between border-b border-nexus-border pb-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded bg-nexus-primary text-nexus-accent flex items-center justify-center font-bold text-sm tracking-wider">
              LG
            </div>
            <div>
              <h2 className="text-base font-bold text-nexus-primary uppercase tracking-wide">
                NEXUS LangGraph Multi-Agent Orchestrator
              </h2>
              <p className="text-xs text-nexus-secondary">
                State Synthesis, Conflict Resolution & Integrated Business Feasibility Verdict
              </p>
            </div>
          </div>

          <button
            onClick={handleRunOrchestration}
            disabled={runningOrchestration}
            className="inline-flex items-center gap-2 bg-nexus-primary text-nexus-accent border border-nexus-accent/50 text-xs font-bold px-5 py-2.5 rounded hover:bg-black transition-all disabled:opacity-50 shadow-sm"
          >
            <Cpu size={14} />
            {runningOrchestration ? "Running LangGraph Workflow..." : orchestratorReport ? "Re-run Multi-Agent Workflow" : "Launch LangGraph Orchestration"}
          </button>
        </div>

        {orchestratorReport ? (
          <div className="space-y-6">
            {/* Top Verdict & Recommendation Banner */}
            <div className="p-5 bg-nexus-bg border border-nexus-border rounded space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-xs font-bold uppercase tracking-wider text-nexus-secondary">
                  Consolidated Strategic Recommendation
                </span>
                <span className={`text-xs px-3 py-1 rounded font-bold uppercase tracking-wider ${
                  orchestratorReport.recommendation === "PROCEED" 
                    ? "bg-emerald-100 text-emerald-800 border border-emerald-300"
                    : orchestratorReport.recommendation === "PROCEED_WITH_CONDITIONS"
                    ? "bg-amber-100 text-amber-800 border border-amber-300"
                    : "bg-red-100 text-red-800 border border-red-300"
                }`}>
                  {orchestratorReport.recommendation}
                </span>
              </div>
              <p className="text-sm font-medium text-nexus-primary leading-relaxed">
                {orchestratorReport.executive_summary}
              </p>
              <div className="text-xs text-nexus-secondary pt-2 border-t border-nexus-border/50">
                <strong>Strategic Rationale:</strong> {orchestratorReport.recommendation_rationale}
              </div>
            </div>

            {/* Specialist Coverage Dashboard */}
            <div className="grid grid-cols-4 gap-3">
              <div className="p-3 bg-white border border-nexus-border rounded text-xs">
                <span className="text-[10px] font-bold text-nexus-secondary uppercase block">Market Demand (A1)</span>
                <strong className="text-sm text-nexus-primary block mt-1">
                  ${Number(orchestratorReport.market_feasibility_summary?.som || 0).toLocaleString()}
                </strong>
                <span className="text-[10px] text-emerald-600 font-medium">Serviceable SOM</span>
              </div>
              <div className="p-3 bg-white border border-nexus-border rounded text-xs">
                <span className="text-[10px] font-bold text-nexus-secondary uppercase block">Competition (A2)</span>
                <strong className="text-sm text-nexus-primary block mt-1">
                  {orchestratorReport.competitive_feasibility_summary?.threat_level || "MODERATE"}
                </strong>
                <span className="text-[10px] text-nexus-secondary font-medium">
                  {orchestratorReport.competitive_feasibility_summary?.competitor_count || 0} competitors profiled
                </span>
              </div>
              <div className="p-3 bg-white border border-nexus-border rounded text-xs">
                <span className="text-[10px] font-bold text-nexus-secondary uppercase block">Financial Feasibility (A3)</span>
                <strong className="text-sm text-nexus-primary block mt-1">
                  ${Number(orchestratorReport.financial_feasibility_summary?.npv || 0).toLocaleString()}
                </strong>
                <span className="text-[10px] text-emerald-600 font-medium">3-Year DCF NPV</span>
              </div>
              <div className="p-3 bg-white border border-nexus-border rounded text-xs">
                <span className="text-[10px] font-bold text-nexus-secondary uppercase block">Operations & Permits (A4)</span>
                <strong className="text-sm text-nexus-primary block mt-1">
                  {orchestratorReport.operational_feasibility_summary?.operational_verdict || "FEASIBLE"}
                </strong>
                <span className="text-[10px] text-nexus-secondary font-medium">
                  {orchestratorReport.operational_feasibility_summary?.statutory_requirements_count || 0} approvals mapped
                </span>
              </div>
            </div>

            {/* Cross-Agent Synergies and Conflicts */}
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-white border border-nexus-border rounded space-y-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <CheckCircle2 size={13} className="text-emerald-600" />
                  Validated Cross-Agent Synergies
                </h4>
                <ul className="text-xs text-nexus-secondary space-y-1.5 list-disc pl-4">
                  {orchestratorReport.shared_synergies.map((s, idx) => (
                    <li key={idx}>{s}</li>
                  ))}
                </ul>
              </div>

              <div className="p-4 bg-white border border-nexus-border rounded space-y-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <AlertCircle size={13} className="text-amber-600" />
                  Identified Cross-Agent Discrepancies ({orchestratorReport.unresolved_conflicts.length})
                </h4>
                {orchestratorReport.unresolved_conflicts.length === 0 ? (
                  <p className="text-xs text-emerald-600">Zero critical conflicts detected. Specialist assumptions align.</p>
                ) : (
                  <div className="space-y-2">
                    {orchestratorReport.unresolved_conflicts.map((c, idx) => (
                      <div key={idx} className="p-2 bg-nexus-bg border border-nexus-border rounded text-xs">
                        <div className="flex justify-between items-center">
                          <strong className="text-[11px] text-nexus-primary">{c.conflict_type}</strong>
                          <span className="text-[9px] px-1 py-0.5 rounded bg-amber-100 text-amber-800 font-semibold">{c.severity}</span>
                        </div>
                        <p className="text-[10px] text-nexus-secondary mt-1">{c.description}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>

            {/* Inter-Agent Message Log */}
            {orchestrationMessages.length > 0 && (
              <div className="p-4 bg-white border border-nexus-border rounded space-y-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Activity size={13} className="text-nexus-accent" />
                  Inter-Agent Communication & Challenge Log ({orchestrationMessages.length} Messages)
                </h4>
                <div className="space-y-1.5 max-h-40 overflow-y-auto">
                  {orchestrationMessages.map((msg, i) => (
                    <div key={i} className="p-2 bg-nexus-bg rounded border border-nexus-border flex justify-between items-center text-xs">
                      <div>
                        <span className="font-semibold text-nexus-primary">[{msg.sender_agent_id}] → [{msg.recipient_agent_id}]: </span>
                        <span className="text-nexus-secondary">{msg.subject}</span>
                      </div>
                      <span className="text-[9px] px-1.5 py-0.5 rounded bg-white border border-nexus-border text-nexus-secondary font-mono">
                        {msg.message_type}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="p-6 text-center bg-nexus-bg border border-dashed border-nexus-border rounded space-y-2">
            <p className="text-xs text-nexus-secondary">
              LangGraph Multi-Agent Orchestration has not been executed for this opportunity yet.
            </p>
            <p className="text-[11px] text-nexus-secondary">
              Click "Launch LangGraph Orchestration" above to dispatch all four specialist agents simultaneously, resolve cross-agent assumption discrepancies, and synthesize an integrated business decision report.
            </p>
          </div>
        )}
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
            disabled={runningAgent1}
            className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded hover:bg-black transition-colors disabled:opacity-50"
          >
            <Play size={12} />
            {runningAgent1 ? "Running Research Pipeline..." : marketReport ? "Re-run Agent 1" : "Execute Market Agent"}
          </button>
        </div>

        {marketReport ? (
          <div className="space-y-6">
            <div className="p-4 bg-nexus-bg border border-nexus-border rounded space-y-2">
              <span className="text-[10px] font-bold uppercase tracking-wider text-nexus-secondary">Executive Assessment</span>
              <p className="text-xs text-nexus-primary leading-relaxed font-medium">{marketReport.executive_summary}</p>
              <div className="flex items-center gap-4 pt-1 text-xs text-nexus-secondary">
                <span>Opportunity Score: <strong className="text-nexus-primary">{(marketReport.overall_opportunity_score * 100).toFixed(0)}%</strong></span>
                <span>Confidence: <strong className="text-nexus-primary">{marketReport.confidence_rationale}</strong></span>
              </div>
            </div>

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
          </div>
        ) : (
          <div className="p-8 text-center bg-nexus-bg border border-dashed border-nexus-border rounded">
            <p className="text-xs text-nexus-secondary">Agent 1 has not generated a Market Opportunity Report for this venture yet.</p>
          </div>
        )}
      </div>

      {/* AGENT 2: COMPETITOR & STRATEGIC INTELLIGENCE SPECIALIST PANEL */}
      <div className="bg-nexus-card border border-nexus-border rounded p-6 space-y-6">
        <div className="flex items-center justify-between border-b border-nexus-border pb-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-nexus-accent text-nexus-sidebar flex items-center justify-center font-bold text-xs">
              A2
            </div>
            <div>
              <h3 className="text-sm font-bold text-nexus-primary uppercase tracking-wide">
                Agent 2: Competitor & Strategic Intelligence
              </h3>
              <p className="text-xs text-nexus-secondary">
                Integrated from Teammate Repo • Core Question: "How can this business compete successfully?"
              </p>
            </div>
          </div>

          <button
            onClick={handleRunAgent2}
            disabled={runningAgent2}
            className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded hover:bg-black transition-colors disabled:opacity-50"
          >
            <Play size={12} />
            {runningAgent2 ? "Analyzing Competitor Landscape..." : competitorReport ? "Re-run Agent 2" : "Execute Competitor Agent"}
          </button>
        </div>

        {competitorReport ? (
          <div className="space-y-6">
            {/* Executive Summary */}
            <div className="p-4 bg-nexus-bg border border-nexus-border rounded space-y-2">
              <span className="text-[10px] font-bold uppercase tracking-wider text-nexus-secondary">Strategic Competitive Verdict</span>
              <p className="text-xs text-nexus-primary leading-relaxed font-medium">{competitorReport.executive_summary}</p>
              <div className="flex items-center gap-4 pt-1 text-xs text-nexus-secondary">
                <span>Threat Level: <strong className="text-amber-600">{competitorReport.overall_competitive_threat_level}</strong></span>
                <span>Verdict: <strong className="text-nexus-primary">{competitorReport.strategic_verdict}</strong></span>
              </div>
            </div>

            {/* Competitor Profiles */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3 flex items-center gap-2">
                <Target size={14} className="text-nexus-accent" />
                Discovered Competitors ({competitorReport.competitors.length} Profiles)
              </h4>
              <div className="grid grid-cols-3 gap-4">
                {competitorReport.competitors.map((comp, idx) => (
                  <div key={idx} className="p-4 bg-white border border-nexus-border rounded space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-bold text-nexus-primary">{comp.name}</span>
                      <span className="text-[10px] px-1.5 py-0.5 rounded bg-nexus-bg border border-nexus-border font-medium">
                        {comp.competitor_type}
                      </span>
                    </div>
                    <p className="text-[11px] text-nexus-secondary">Positioning: {comp.market_positioning}</p>
                    {comp.price_range && (
                      <p className="text-xs font-semibold text-nexus-primary">
                        Typical: ${comp.price_range.typical_price.toLocaleString()} USD
                      </p>
                    )}
                    <div className="pt-1 text-[11px]">
                      <strong className="text-emerald-700 block">Strengths:</strong>
                      <span className="text-nexus-secondary">{comp.strengths.slice(0, 2).join(", ")}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Market Gaps & Strategic Differentiation */}
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-white border border-nexus-border rounded space-y-2">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Crosshair size={13} className="text-nexus-accent" />
                  Identified Market White Spaces
                </h5>
                {competitorReport.market_gaps.map((gap, i) => (
                  <div key={i} className="text-xs pt-1 border-t border-nexus-border">
                    <strong className="text-nexus-primary block">{gap.title}</strong>
                    <p className="text-nexus-secondary text-[11px] mt-0.5">{gap.description}</p>
                  </div>
                ))}
              </div>

              <div className="p-4 bg-white border border-nexus-border rounded space-y-2">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Award size={13} className="text-nexus-accent" />
                  Recommended Differentiation Strategies
                </h5>
                {competitorReport.differentiation_strategies.map((strat, i) => (
                  <div key={i} className="text-xs pt-1 border-t border-nexus-border">
                    <strong className="text-nexus-primary block">{strat.title}</strong>
                    <p className="text-nexus-secondary text-[11px] mt-0.5">{strat.description}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="p-8 text-center bg-nexus-bg border border-dashed border-nexus-border rounded">
            <p className="text-xs text-nexus-secondary">Agent 2 has not generated a Competitive Intelligence Report for this venture yet.</p>
            <p className="text-[11px] text-nexus-secondary mt-1">Click "Execute Competitor Agent" above to run competitor discovery and positioning analysis.</p>
          </div>
        )}
      </div>

      {/* AGENT 3: FINANCIAL FEASIBILITY & INVESTMENT AGENT PANEL */}
      <div className="bg-nexus-card border border-nexus-border rounded p-6 space-y-6">
        <div className="flex items-center justify-between border-b border-nexus-border pb-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-emerald-700 text-white flex items-center justify-center font-bold text-xs">
              A3
            </div>
            <div>
              <h3 className="text-sm font-bold text-nexus-primary uppercase tracking-wide">
                Agent 3: Financial Feasibility & Investment Intelligence
              </h3>
              <p className="text-xs text-nexus-secondary">
                Deterministic Cash Flows & Returns • Core Question: "Can this business generate sustainable returns?"
              </p>
            </div>
          </div>

          <button
            onClick={handleRunAgent3}
            disabled={runningAgent3}
            className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded hover:bg-black transition-colors disabled:opacity-50"
          >
            <Play size={12} />
            {runningAgent3 ? "Evaluating Financial Models..." : financialReport ? "Re-run Agent 3" : "Execute Financial Agent"}
          </button>
        </div>

        {financialReport ? (
          <div className="space-y-6">
            {/* Executive Summary & Viability Verdict */}
            <div className="p-4 bg-nexus-bg border border-nexus-border rounded space-y-2">
              <span className="text-[10px] font-bold uppercase tracking-wider text-nexus-secondary">Financial Viability Assessment</span>
              <p className="text-xs text-nexus-primary leading-relaxed font-medium">{financialReport.executive_summary}</p>
              <div className="flex items-center gap-6 pt-1 text-xs text-nexus-secondary">
                <span>Verdict: <strong className={financialReport.overall_financial_viability_verdict === "VIABLE" ? "text-emerald-700" : "text-amber-600"}>{financialReport.overall_financial_viability_verdict}</strong></span>
                <span>Adequacy: <strong className="text-nexus-primary">{financialReport.capital_adequacy_assessment}</strong></span>
              </div>
            </div>

            {/* Investment Return Metrics Cards */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3 flex items-center gap-2">
                <Calculator size={14} className="text-nexus-accent" />
                Key Investment Return Metrics (3-Year Horizon)
              </h4>
              <div className="grid grid-cols-4 gap-4">
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">Net Present Value (NPV)</span>
                  <p className="text-lg font-bold text-emerald-600 mt-1">
                    ${Number(financialReport.returns.net_present_value).toLocaleString()}
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">Discount Rate: {(financialReport.returns.discount_rate_annual * 100).toFixed(0)}%</p>
                </div>
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">Internal Rate of Return (IRR)</span>
                  <p className="text-lg font-bold text-nexus-primary mt-1">
                    {financialReport.returns.internal_rate_of_return !== null ? `${(financialReport.returns.internal_rate_of_return * 100).toFixed(1)}%` : "N/A"}
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">Annualized cash flow return</p>
                </div>
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">Payback Period</span>
                  <p className="text-lg font-bold text-nexus-primary mt-1">
                    {financialReport.returns.payback_period_months !== null ? `${financialReport.returns.payback_period_months} mo` : "N/A"}
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">Estimated break-even recovery</p>
                </div>
                <div className="p-4 bg-white border border-nexus-border rounded">
                  <span className="text-[11px] font-semibold text-nexus-secondary block">3-Year ROI</span>
                  <p className="text-lg font-bold text-emerald-600 mt-1">
                    {financialReport.returns.roi_three_year_percentage.toFixed(1)}%
                  </p>
                  <p className="text-[10px] text-nexus-secondary mt-1">Total cumulative net profit / CAPEX</p>
                </div>
              </div>
            </div>

            {/* CAPEX & OPEX Breakdowns */}
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <div className="flex justify-between items-center">
                  <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                    <PieChart size={13} className="text-nexus-accent" />
                    Initial CAPEX: ${Number(financialReport.capex.total_capex).toLocaleString()}
                  </h5>
                </div>
                <div className="space-y-1.5 text-xs">
                  {financialReport.capex.items.map((item, idx) => (
                    <div key={idx} className="flex justify-between py-1 border-b border-nexus-border/50 text-[11px]">
                      <span className="text-nexus-secondary">{item.category}</span>
                      <strong className="text-nexus-primary">${Number(item.amount).toLocaleString()}</strong>
                    </div>
                  ))}
                </div>
              </div>

              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <div className="flex justify-between items-center">
                  <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                    <DollarSign size={13} className="text-nexus-accent" />
                    Annual OPEX: ${Number(financialReport.opex.total_annual_opex).toLocaleString()} (${Number(financialReport.opex.total_monthly_opex).toLocaleString()}/mo)
                  </h5>
                </div>
                <div className="space-y-1.5 text-xs">
                  {financialReport.opex.items.map((item, idx) => (
                    <div key={idx} className="flex justify-between py-1 border-b border-nexus-border/50 text-[11px]">
                      <span className="text-nexus-secondary">{item.category}</span>
                      <strong className="text-nexus-primary">${Number(item.annual_amount).toLocaleString()}/yr</strong>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Revenue Scenarios & Break-Even Analysis */}
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <BarChart3 size={13} className="text-nexus-accent" />
                  Revenue Projections (3 Scenarios)
                </h5>
                <div className="space-y-2">
                  {Object.entries(financialReport.revenue_scenarios).map(([name, s]) => (
                    <div key={name} className="p-2.5 bg-nexus-bg rounded border border-nexus-border flex justify-between items-center">
                      <div>
                        <span className="text-[10px] font-bold text-nexus-secondary uppercase block">{s.scenario_name}</span>
                        <span className="text-xs font-semibold text-nexus-primary">{s.monthly_units_or_subscribers} units/mo</span>
                      </div>
                      <div className="text-right">
                        <span className="text-xs font-bold text-nexus-primary">${Number(s.annual_revenue).toLocaleString()}/yr</span>
                        <span className="text-[10px] text-nexus-secondary block">GP: ${Number(s.annual_gross_profit).toLocaleString()}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Activity size={13} className="text-nexus-accent" />
                  Break-Even & Sensitivity
                </h5>
                <div className="p-3 bg-nexus-bg rounded border border-nexus-border space-y-1.5">
                  <span className="text-[11px] font-bold text-nexus-primary block">Break-Even Point</span>
                  <p className="text-xs text-nexus-secondary">
                    Requires <strong>{financialReport.break_even.break_even_units_monthly} units/month</strong> (${Number(financialReport.break_even.break_even_revenue_monthly || 0).toLocaleString()} revenue) at a contribution margin ratio of {(financialReport.break_even.contribution_margin_ratio * 100).toFixed(1)}%.
                  </p>
                </div>
                {financialReport.monte_carlo && (
                  <div className="p-3 bg-nexus-bg rounded border border-nexus-border space-y-1">
                    <span className="text-[11px] font-bold text-nexus-primary block">Monte Carlo Simulation ({financialReport.monte_carlo.simulation_runs} runs)</span>
                    <div className="flex justify-between text-[11px] pt-1">
                      <span>P10: <strong>${Number(financialReport.monte_carlo.p10_npv).toLocaleString()}</strong></span>
                      <span>P50: <strong>${Number(financialReport.monte_carlo.p50_npv).toLocaleString()}</strong></span>
                      <span>P90: <strong>${Number(financialReport.monte_carlo.p90_npv).toLocaleString()}</strong></span>
                    </div>
                    <p className="text-[10px] text-nexus-secondary pt-0.5">Loss Probability: {(financialReport.monte_carlo.probability_of_loss * 100).toFixed(1)}%</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        ) : (
          <div className="p-8 text-center bg-nexus-bg border border-dashed border-nexus-border rounded">
            <p className="text-xs text-nexus-secondary">Agent 3 has not generated a Financial Feasibility Report for this venture yet.</p>
            <p className="text-[11px] text-nexus-secondary mt-1">Click "Execute Financial Agent" above to run deterministic cash flow, break-even, and DCF return modeling.</p>
          </div>
        )}
      </div>

      {/* AGENT 4: OPERATIONAL & REGULATORY INTELLIGENCE SPECIALIST PANEL */}
      <div className="bg-nexus-card border border-nexus-border rounded p-6 space-y-6">
        <div className="flex items-center justify-between border-b border-nexus-border pb-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-amber-700 text-white flex items-center justify-center font-bold text-xs">
              A4
            </div>
            <div>
              <h3 className="text-sm font-bold text-nexus-primary uppercase tracking-wide">
                Agent 4: Operational & Regulatory Intelligence
              </h3>
              <p className="text-xs text-nexus-secondary">
                Permits, Facilities, Workforce, Supply Chain & Roadmap • Core Question: "Can this business be established and operated?"
              </p>
            </div>
          </div>

          <button
            onClick={handleRunAgent4}
            disabled={runningAgent4}
            className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-semibold px-4 py-2 rounded hover:bg-black transition-colors disabled:opacity-50"
          >
            <Play size={12} />
            {runningAgent4 ? "Analyzing Operational Viability..." : operationalReport ? "Re-run Agent 4" : "Execute Operational Agent"}
          </button>
        </div>

        {operationalReport ? (
          <div className="space-y-6">
            {/* Executive Summary & Feasibility Verdict */}
            <div className="p-4 bg-nexus-bg border border-nexus-border rounded space-y-2">
              <span className="text-[10px] font-bold uppercase tracking-wider text-nexus-secondary">Operational Feasibility Assessment</span>
              <p className="text-xs text-nexus-primary leading-relaxed font-medium">{operationalReport.executive_summary}</p>
              <div className="flex items-center gap-6 pt-1 text-xs text-nexus-secondary">
                <span>Verdict: <strong className={operationalReport.overall_verdict === "FEASIBLE" ? "text-emerald-700" : "text-amber-600"}>{operationalReport.overall_verdict}</strong></span>
                <span>Jurisdiction: <strong className="text-nexus-primary">{operationalReport.jurisdiction.country} ({operationalReport.jurisdiction.state_or_province || "General"})</strong></span>
                <span>Facility: <strong className="text-nexus-primary">{operationalReport.infrastructure.facility_type}</strong></span>
              </div>
            </div>

            {/* Regulatory Compliance Cards */}
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3 flex items-center gap-2">
                <FileCheck size={14} className="text-nexus-accent" />
                Statutory Approvals & Regulatory Compliance ({operationalReport.regulatory_compliance.length} Requirements)
              </h4>
              <div className="grid grid-cols-2 gap-4">
                {operationalReport.regulatory_compliance.map((req, idx) => (
                  <div key={idx} className="p-4 bg-white border border-nexus-border rounded space-y-2">
                    <div className="flex justify-between items-start">
                      <span className="text-xs font-bold text-nexus-primary">{req.requirement_name}</span>
                      <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                        req.applicability === "MANDATORY" ? "bg-red-50 text-red-700 border border-red-200" : "bg-nexus-bg text-nexus-secondary"
                      }`}>
                        {req.applicability}
                      </span>
                    </div>
                    <p className="text-[11px] text-nexus-secondary">{req.why_applies}</p>
                    <div className="text-[11px] space-y-0.5 pt-1 border-t border-nexus-border/50 text-nexus-secondary">
                      <div><strong>Authority:</strong> {req.regulatory_authority}</div>
                      <div><strong>Estimated Timeline:</strong> {req.estimated_processing_time || "Standard"}</div>
                      {req.fees && <div><strong>Fees:</strong> {req.fees}</div>}
                    </div>
                    {req.official_reference_url && (
                      <a 
                        href={req.official_reference_url} 
                        target="_blank" 
                        rel="noreferrer" 
                        className="inline-flex items-center gap-1 text-[10px] text-blue-600 hover:underline pt-1"
                      >
                        Official Reference Source <ExternalLink size={10} />
                      </a>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Infrastructure & Workforce Schedules */}
            <div className="grid grid-cols-2 gap-4">
              {/* Infrastructure */}
              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Building size={13} className="text-nexus-accent" />
                  Facility & Utilities Assessment
                </h5>
                <div className="space-y-1.5 text-xs">
                  <div className="flex justify-between py-1 border-b border-nexus-border/50">
                    <span className="text-nexus-secondary">Recommended Facility:</span>
                    <strong className="text-nexus-primary">{operationalReport.infrastructure.facility_type}</strong>
                  </div>
                  <div className="flex justify-between py-1 border-b border-nexus-border/50">
                    <span className="text-nexus-secondary">Space Sizing:</span>
                    <strong className="text-nexus-primary">{operationalReport.infrastructure.space_requirement_sqft ? `${operationalReport.infrastructure.space_requirement_sqft} sqft` : "Flexible"}</strong>
                  </div>
                  <div className="flex justify-between py-1 border-b border-nexus-border/50">
                    <span className="text-nexus-secondary">Monthly Facility Lease:</span>
                    <strong className="text-nexus-primary">${Number(operationalReport.infrastructure.estimated_monthly_facility_cost).toLocaleString()}/mo</strong>
                  </div>
                  <div className="pt-2">
                    <strong className="text-[11px] text-nexus-primary block mb-1">Critical Utilities:</strong>
                    <ul className="list-disc pl-4 text-[11px] text-nexus-secondary space-y-0.5">
                      {operationalReport.infrastructure.critical_utilities.map((u, i) => (
                        <li key={i}>{u}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>

              {/* Workforce */}
              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Briefcase size={13} className="text-nexus-accent" />
                  Workforce & Staffing ({operationalReport.workforce.total_initial_headcount} Staff • ${Number(operationalReport.workforce.total_monthly_payroll).toLocaleString()}/mo)
                </h5>
                <div className="space-y-2 text-xs">
                  {operationalReport.workforce.roles.map((r, i) => (
                    <div key={i} className="p-2 bg-nexus-bg rounded border border-nexus-border flex justify-between items-center text-[11px]">
                      <div>
                        <span className="font-bold text-nexus-primary">{r.role_title}</span>
                        <span className="text-[10px] text-nexus-secondary block">{r.headcount} employee(s) • {r.employment_type}</span>
                      </div>
                      <strong className="text-nexus-primary">${Number(r.total_monthly_cost).toLocaleString()}/mo</strong>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Supply Chain & Operational Risks */}
            <div className="grid grid-cols-2 gap-4">
              {/* Supply Chain */}
              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <Truck size={13} className="text-nexus-accent" />
                  Supply Chain Intelligence ({operationalReport.supply_chain.suppliers.length} Sources)
                </h5>
                <div className="space-y-2">
                  {operationalReport.supply_chain.suppliers.map((s, idx) => (
                    <div key={idx} className="p-2.5 bg-nexus-bg rounded border border-nexus-border text-xs space-y-1">
                      <div className="flex justify-between items-center">
                        <span className="font-bold text-nexus-primary">{s.supplier_name}</span>
                        <span className="text-[10px] px-1 py-0.5 rounded bg-white border border-nexus-border font-medium">
                          {s.category}
                        </span>
                      </div>
                      <p className="text-[11px] text-nexus-secondary">{s.notes || s.products_services.join(", ")}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Operational Risk Matrix */}
              <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
                <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                  <ShieldAlert size={13} className="text-nexus-accent" />
                  Operational Risk Assessment
                </h5>
                <div className="space-y-2">
                  {operationalReport.operational_risks.map((risk, idx) => (
                    <div key={idx} className="p-2.5 bg-nexus-bg rounded border border-nexus-border text-xs space-y-1">
                      <div className="flex justify-between items-center">
                        <span className="font-bold text-nexus-primary">{risk.risk_name}</span>
                        <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                          risk.risk_score >= 12 ? "bg-amber-100 text-amber-800" : "bg-emerald-50 text-emerald-700"
                        }`}>
                          Score: {risk.risk_score}/25
                        </span>
                      </div>
                      <p className="text-[11px] text-nexus-secondary">{risk.mitigation_strategy}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Launch Roadmap */}
            <div className="p-4 bg-white border border-nexus-border rounded space-y-3">
              <h5 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-1.5">
                <MapPin size={13} className="text-nexus-accent" />
                Business Establishment & Launch Roadmap ({operationalReport.launch_roadmap.length} Phased Milestones)
              </h5>
              <div className="grid grid-cols-3 gap-3">
                {operationalReport.launch_roadmap.map((m) => (
                  <div key={m.milestone_id} className="p-3 bg-nexus-bg rounded border border-nexus-border text-xs space-y-1.5">
                    <div className="flex justify-between items-center">
                      <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-nexus-primary text-white">
                        Phase {m.phase_number}
                      </span>
                      <span className="text-[10px] text-nexus-secondary font-medium">{m.estimated_duration_weeks} wks</span>
                    </div>
                    <strong className="text-nexus-primary block text-[11px]">{m.name}</strong>
                    <p className="text-[10px] text-nexus-secondary leading-relaxed">{m.description}</p>
                    <div className="text-[10px] text-nexus-primary pt-1 border-t border-nexus-border/50">
                      <strong>Budget:</strong> ${Number(m.estimated_cost).toLocaleString()}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="p-8 text-center bg-nexus-bg border border-dashed border-nexus-border rounded">
            <p className="text-xs text-nexus-secondary">Agent 4 has not generated an Operational Feasibility Report for this venture yet.</p>
            <p className="text-[11px] text-nexus-secondary mt-1">Click "Execute Operational Agent" above to run licensing, facilities, workforce, and roadmap modeling.</p>
          </div>
        )}
      </div>

      {/* CENTRALIZED EVIDENCE EXPLORER & CSV EXPORTS */}
      <div className="bg-nexus-card border border-nexus-border rounded p-6 space-y-4">
        <div className="flex justify-between items-center border-b border-nexus-border pb-3">
          <div>
            <h3 className="text-sm font-bold text-nexus-primary uppercase tracking-wide flex items-center gap-2">
              <Compass size={15} className="text-nexus-accent" />
              Evidence Explorer & Data Exports
            </h3>
            <p className="text-xs text-nexus-secondary">Download tabular datasets and verifiable external source citations.</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={() => window.open(`http://127.0.0.1:8000/api/v1/investigations/${id}/exports/financial.csv`, '_blank')}
              className="px-2.5 py-1 text-xs bg-white border border-nexus-border rounded hover:bg-nexus-bg text-nexus-primary font-medium"
            >
              Financial CSV
            </button>
            <button
              onClick={() => window.open(`http://127.0.0.1:8000/api/v1/investigations/${id}/exports/risks.csv`, '_blank')}
              className="px-2.5 py-1 text-xs bg-white border border-nexus-border rounded hover:bg-nexus-bg text-nexus-primary font-medium"
            >
              Risks CSV
            </button>
            <button
              onClick={() => window.open(`http://127.0.0.1:8000/api/v1/investigations/${id}/exports/roadmap.csv`, '_blank')}
              className="px-2.5 py-1 text-xs bg-white border border-nexus-border rounded hover:bg-nexus-bg text-nexus-primary font-medium"
            >
              Roadmap CSV
            </button>
            <button
              onClick={() => window.open(`http://127.0.0.1:8000/api/v1/investigations/${id}/exports/evidence.csv`, '_blank')}
              className="px-2.5 py-1 text-xs bg-white border border-nexus-border rounded hover:bg-nexus-bg text-nexus-primary font-medium"
            >
              Evidence CSV
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
