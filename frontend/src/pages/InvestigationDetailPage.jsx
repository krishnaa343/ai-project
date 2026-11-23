import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { 
  ArrowLeft, Play, Cpu, CheckCircle2, AlertCircle, TrendingUp, Users, Compass, 
  DollarSign, ExternalLink, ShieldAlert, Award, Crosshair, Target, BarChart3,
  Calculator, PieChart, Activity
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
    </div>
  );
}
