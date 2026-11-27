import React, { useEffect, useState, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft, Download, FileText, Table, AlertCircle, CheckCircle2,
  TrendingUp, Users, Shield, MapPin, DollarSign, Activity, ExternalLink,
  ChevronDown, ChevronUp, Sparkles, Loader2, RefreshCw
} from 'lucide-react';
import {
  BarChart, Bar, PieChart, Pie, Cell, LineChart, Line,
  XAxis, YAxis, Tooltip, ResponsiveContainer, Legend
} from 'recharts';
import api from '../services/api';

// ─── Config ──────────────────────────────────────────────────────────────────

const VERDICT_CONFIG = {
  PROCEED: {
    color: 'emerald',
    bgClass: 'bg-emerald-50 border-emerald-300',
    textClass: 'text-emerald-800',
    badgeClass: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    label: 'Proceed',
  },
  PROCEED_WITH_CONDITIONS: {
    color: 'amber',
    bgClass: 'bg-amber-50 border-amber-300',
    textClass: 'text-amber-800',
    badgeClass: 'bg-amber-100 text-amber-800 border-amber-300',
    label: 'Proceed With Conditions',
  },
  REQUIRES_FURTHER_RESEARCH: {
    color: 'blue',
    bgClass: 'bg-blue-50 border-blue-300',
    textClass: 'text-blue-800',
    badgeClass: 'bg-blue-100 text-blue-800 border-blue-300',
    label: 'Reconsider',
  },
  DO_NOT_PROCEED: {
    color: 'red',
    bgClass: 'bg-red-50 border-red-300',
    textClass: 'text-red-800',
    badgeClass: 'bg-red-100 text-red-800 border-red-300',
    label: 'Do Not Proceed',
  },
  INSUFFICIENT_INFORMATION: {
    color: 'gray',
    bgClass: 'bg-gray-50 border-gray-300',
    textClass: 'text-gray-700',
    badgeClass: 'bg-gray-100 text-gray-700 border-gray-300',
    label: 'Insufficient Evidence',
  },
};

const CHART_COLORS = ['#111827', '#F59E0B', '#10B981', '#6366F1', '#EF4444', '#8B5CF6'];

// ─── Helper components ────────────────────────────────────────────────────────

function KpiCard({ label, value, sub, highlight }) {
  return (
    <div className={`p-4 rounded-xl border ${highlight ? 'bg-nexus-primary border-nexus-primary text-white' : 'bg-nexus-card border-nexus-border'}`}>
      <p className={`text-[10px] font-bold uppercase tracking-wider ${highlight ? 'text-white/70' : 'text-nexus-secondary'}`}>{label}</p>
      <p className={`text-xl font-bold mt-1 leading-tight ${highlight ? 'text-white' : 'text-nexus-primary'}`}>{value ?? '—'}</p>
      {sub && <p className={`text-[10px] mt-1 ${highlight ? 'text-white/60' : 'text-nexus-secondary'}`}>{sub}</p>}
    </div>
  );
}

function SectionTab({ tabs, active, setActive }) {
  return (
    <div className="flex border-b border-nexus-border">
      {tabs.map((t) => (
        <button
          key={t.key}
          onClick={() => setActive(t.key)}
          className={`px-5 py-3 text-xs font-semibold uppercase tracking-wider border-b-2 transition-colors ${
            active === t.key
              ? 'border-nexus-primary text-nexus-primary'
              : 'border-transparent text-nexus-secondary hover:text-nexus-primary'
          }`}
        >
          {t.label}
        </button>
      ))}
    </div>
  );
}

function Badge({ text, color = 'gray' }) {
  const map = {
    green: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    red: 'bg-red-100 text-red-800 border-red-200',
    amber: 'bg-amber-100 text-amber-800 border-amber-200',
    blue: 'bg-blue-100 text-blue-800 border-blue-200',
    gray: 'bg-gray-100 text-gray-700 border-gray-200',
  };
  return (
    <span className={`inline-block text-[10px] font-semibold px-2 py-0.5 rounded border uppercase tracking-wider ${map[color] || map.gray}`}>
      {text}
    </span>
  );
}

function fmt(n, prefix = '$') {
  if (n == null || isNaN(n)) return '—';
  const v = Number(n);
  if (Math.abs(v) >= 1_000_000) return `${prefix}${(v / 1_000_000).toFixed(2)}M`;
  if (Math.abs(v) >= 1_000) return `${prefix}${(v / 1_000).toFixed(1)}K`;
  return `${prefix}${v.toLocaleString()}`;
}

function fmtPct(n) {
  if (n == null || isNaN(n)) return '—';
  return `${(Number(n) * 100).toFixed(1)}%`;
}

// ─── Expandable detail section ────────────────────────────────────────────────

function Expandable({ title, children, defaultOpen = false }) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="border border-nexus-border rounded-xl overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between px-5 py-3 bg-nexus-card hover:bg-nexus-bg transition-colors text-left"
      >
        <span className="text-xs font-bold uppercase tracking-wider text-nexus-primary">{title}</span>
        {open ? <ChevronUp size={14} className="text-nexus-secondary" /> : <ChevronDown size={14} className="text-nexus-secondary" />}
      </button>
      {open && <div className="p-5 bg-nexus-card border-t border-nexus-border">{children}</div>}
    </div>
  );
}

// ─── Main Page ────────────────────────────────────────────────────────────────

export default function InvestigationDetailPage() {
  const { id } = useParams();

  const [data, setData]           = useState(null);
  const [loading, setLoading]     = useState(true);
  const [error, setError]         = useState(null);
  const [activeTab, setActiveTab] = useState('market');

  // Report data from each agent + orchestrator
  const [orchestratorReport, setOrchestratorReport] = useState(null);
  const [marketReport,       setMarketReport]       = useState(null);
  const [competitorReport,   setCompetitorReport]   = useState(null);
  const [financialReport,    setFinancialReport]    = useState(null);
  const [operationalReport,  setOperationalReport]  = useState(null);
  const [conflicts,          setConflicts]          = useState([]);

  // One-click re-analysis
  const [rerunning, setRerunning] = useState(false);

  const apiBase = api.defaults.baseURL || 'http://localhost:8000/api/v1';

  const fetchAll = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const mainRes = await api.get(`/investigations/${id}`);
      setData(mainRes.data);

      // Fetch orchestrator report and all 4 specialist agent reports directly in parallel
      const [orchRes, conflictsRes, marketRes, compRes, finRes, opRes] = await Promise.allSettled([
        api.get(`/investigations/${id}/orchestrate/report`),
        api.get(`/investigations/${id}/orchestrate/conflicts`),
        api.get(`/investigations/${id}/agents/market/report`),
        api.get(`/investigations/${id}/agents/competitor/report`),
        api.get(`/investigations/${id}/agents/financial/report`),
        api.get(`/investigations/${id}/agents/operational/report`),
      ]);

      if (orchRes.status === 'fulfilled' && orchRes.value?.data) {
        setOrchestratorReport(orchRes.value.data);
      }
      if (conflictsRes.status === 'fulfilled' && conflictsRes.value?.data) {
        setConflicts(conflictsRes.value.data || []);
      }
      if (marketRes.status === 'fulfilled' && marketRes.value?.data) {
        setMarketReport(marketRes.value.data);
      }
      if (compRes.status === 'fulfilled' && compRes.value?.data) {
        setCompetitorReport(compRes.value.data);
      }
      if (finRes.status === 'fulfilled' && finRes.value?.data) {
        setFinancialReport(finRes.value.data);
      }
      if (opRes.status === 'fulfilled' && opRes.value?.data) {
        setOperationalReport(opRes.value.data);
      }
    } catch (e) {
      setError(e.message || 'Failed to load investigation details');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => { fetchAll(); }, [fetchAll]);

  // Auto-refresh when analysis is currently executing in background
  useEffect(() => {
    if (data && !orchestratorReport && ['RUNNING', 'IN_PROGRESS', 'PENDING', 'PENDING_DISPATCH'].includes(data.status)) {
      const pollTimer = setTimeout(() => {
        fetchAll();
      }, 5000);
      return () => clearTimeout(pollTimer);
    }
  }, [data, orchestratorReport, fetchAll]);

  const handleRerun = async () => {
    setRerunning(true);
    try {
      await api.post(`/investigations/${id}/orchestrate/run`, {}, { timeout: 300000 });
      await fetchAll();
    } catch (e) {
      // even on error, refetch to show partial results
      await fetchAll();
    } finally {
      setRerunning(false);
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <Loader2 size={28} className="animate-spin text-nexus-accent" />
        <p className="text-sm text-nexus-secondary">Loading your business analysis…</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="p-8 text-center max-w-md mx-auto">
        <AlertCircle size={28} className="mx-auto text-red-500 mb-3" />
        <h2 className="text-sm font-semibold text-red-600">Report Not Found</h2>
        <p className="text-xs text-nexus-secondary mt-1">{error || 'No data available.'}</p>
        <Link to="/" className="mt-4 inline-block text-xs text-nexus-primary underline">Back to Dashboard</Link>
      </div>
    );
  }

  const business_input = data?.business_input || {};
  const verdict = orchestratorReport?.recommendation;
  const vc = VERDICT_CONFIG[verdict] || VERDICT_CONFIG.INSUFFICIENT_INFORMATION;

  // ── Financial KPI derivations ──────────────────────────────────────────────
  const fin = orchestratorReport?.financial_feasibility_summary || {};
  const totalCapex = Number(fin.total_capex || financialReport?.capex?.total_capex || 0);
  const annualOpex = Number(fin.annual_opex || 0);
  const monthlyOpex = annualOpex / 12;
  const npv = Number(fin.npv || financialReport?.returns?.net_present_value || 0);
  const roi = Number(fin.roi_percentage || financialReport?.returns?.roi_three_year_percentage || 0);
  const breakEvenUnits = Number(fin.break_even_units_monthly || financialReport?.break_even?.break_even_units_monthly || 0);

  // Revenue estimate from financial agent (handles both Object dict and Array)
  const rawRevScenarios = financialReport?.revenue_scenarios;
  const revScenarios = Array.isArray(rawRevScenarios)
    ? rawRevScenarios
    : (rawRevScenarios && typeof rawRevScenarios === 'object')
    ? Object.values(rawRevScenarios)
    : [];
  const baseRevScenario = revScenarios.find((s) => s?.scenario_name?.toLowerCase().includes('base')) || revScenarios[0];
  const monthlyRevenue = Number(baseRevScenario?.monthly_revenue ?? (baseRevScenario?.annual_revenue ? Number(baseRevScenario.annual_revenue) / 12 : (Number(baseRevScenario?.selling_price_per_unit || 0) * Number(baseRevScenario?.monthly_units_or_subscribers || 0))));
  const monthlyProfit = monthlyRevenue > 0 ? monthlyRevenue - monthlyOpex : null;

  // Confidence
  const confidence = orchestratorReport?.confidence_score
    ? `${(Number(orchestratorReport.confidence_score) * 100).toFixed(0)}%`
    : '—';

  // ── Tabs ───────────────────────────────────────────────────────────────────
  const TABS = [
    { key: 'market',      label: 'Market & Customers' },
    { key: 'competitor',  label: 'Competitor Landscape' },
    { key: 'financial',   label: 'Financial Feasibility' },
    { key: 'operations',  label: 'Operations & Regulations' },
  ];

  // ── Chart data ─────────────────────────────────────────────────────────────
  const tamSamSomData = marketReport?.market_sizing ? [
    { name: 'TAM', value: Number(marketReport.market_sizing.tam?.value || 0) },
    { name: 'SAM', value: Number(marketReport.market_sizing.sam?.value || 0) },
    { name: 'SOM', value: Number(marketReport.market_sizing.som?.value || 0) },
  ] : [];

  const expenseData = financialReport?.opex?.items?.map((item) => ({
    name: item.category,
    value: Number(item.monthly_amount || 0),
  })) || (monthlyOpex > 0 ? [{ name: 'Operating Expenses', value: monthlyOpex }] : []);

  const capexData = financialReport?.capex?.items?.map((item) => ({
    name: item.category,
    value: Number(item.amount || 0),
  })) || [];

  const revVsExpData = revScenarios.length > 0
    ? revScenarios.map((s) => ({
        name: s?.scenario_name?.replace(/_/g, ' ') || 'Scenario',
        Revenue: Number(s?.monthly_revenue ?? (s?.annual_revenue ? Number(s.annual_revenue) / 12 : (Number(s?.selling_price_per_unit || 0) * Number(s?.monthly_units_or_subscribers || 0)))),
        Expenses: monthlyOpex,
      }))
    : monthlyRevenue > 0
    ? [{ name: 'Base Case', Revenue: monthlyRevenue, Expenses: monthlyOpex }]
    : [];

  const competitors = competitorReport?.competitors || [];
  const competitorPriceData = competitors
    .filter((c) => c.price_range?.typical_price)
    .map((c) => ({ name: c.name, price: Number(c.price_range.typical_price) }));

  return (
    <div className="max-w-5xl mx-auto space-y-6 pb-16">
      {/* ── Back + Export bar ─────────────────────────────────────────────── */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <Link to="/" className="inline-flex items-center gap-1.5 text-xs text-nexus-secondary hover:text-nexus-primary transition-colors">
          <ArrowLeft size={14} /> Back to Dashboard
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/reports/download/pdf`, '_blank')}
            className="inline-flex items-center gap-1.5 bg-nexus-primary text-white text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-black transition-colors"
          >
            <Download size={12} /> Export PDF
          </button>
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/reports/export/json`, '_blank')}
            className="inline-flex items-center gap-1.5 bg-nexus-card border border-nexus-border text-nexus-primary text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-nexus-bg transition-colors"
          >
            <FileText size={12} /> JSON
          </button>
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/exports/financial.csv`, '_blank')}
            className="inline-flex items-center gap-1.5 bg-nexus-card border border-nexus-border text-nexus-primary text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-nexus-bg transition-colors"
          >
            <Table size={12} /> Financial CSV
          </button>
          <button
            onClick={() => window.open(`${apiBase}/investigations/${id}/exports/risks.csv`, '_blank')}
            className="inline-flex items-center gap-1.5 bg-nexus-card border border-nexus-border text-nexus-primary text-xs font-semibold px-3 py-1.5 rounded-lg hover:bg-nexus-bg transition-colors"
          >
            <Table size={12} /> Risks CSV
          </button>
        </div>
      </div>

      {/* ── Header ────────────────────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs text-nexus-secondary mb-1">
            <MapPin size={12} />
            {business_input.target_location}
            <span className="text-nexus-border">•</span>
            {business_input.business_category}
            <span className="text-nexus-border">•</span>
            {business_input.expected_scale}
          </div>
          <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">{business_input.idea_name}</h1>
          <p className="text-sm text-nexus-secondary mt-1 max-w-xl">{business_input.description}</p>
        </div>
        {orchestratorReport && (
          <button
            onClick={handleRerun}
            disabled={rerunning}
            className="inline-flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-lg border border-nexus-border text-nexus-primary hover:bg-nexus-bg transition-colors disabled:opacity-50"
          >
            {rerunning ? <Loader2 size={12} className="animate-spin" /> : <RefreshCw size={12} />}
            {rerunning ? 'Re-analysing…' : 'Re-analyse'}
          </button>
        )}
      </div>

      {/* ── SECTION A: Executive Decision ────────────────────────────────── */}
      {orchestratorReport ? (
        <>
          <div className={`p-5 rounded-xl border-2 ${vc.bgClass} space-y-3`}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <Sparkles size={20} className={vc.textClass} />
                <span className={`text-sm font-bold uppercase tracking-wider ${vc.textClass}`}>NEXUS Verdict</span>
              </div>
              <span className={`text-sm font-bold px-4 py-1.5 rounded-full border ${vc.badgeClass}`}>
                {vc.label}
              </span>
            </div>
            <p className={`text-sm font-medium leading-relaxed ${vc.textClass}`}>
              {orchestratorReport.executive_summary}
            </p>
            {orchestratorReport.recommendation_rationale && (
              <p className={`text-xs leading-relaxed ${vc.textClass} opacity-80`}>
                <strong>Why:</strong> {orchestratorReport.recommendation_rationale}
              </p>
            )}
          </div>

          {/* KPI Cards */}
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <KpiCard label="Capital Required" value={fmt(totalCapex)} sub="Total initial investment" highlight />
            <KpiCard label="Est. Monthly Revenue" value={monthlyRevenue > 0 ? fmt(monthlyRevenue) : '—'} sub="Base scenario" />
            <KpiCard label="Est. Monthly Expenses" value={monthlyOpex > 0 ? fmt(monthlyOpex) : '—'} sub="Operating costs" />
            <KpiCard label="Est. Monthly Profit" value={monthlyProfit != null ? fmt(monthlyProfit) : '—'} sub="Revenue minus OPEX" />
            <KpiCard label="Break-Even (Units/mo)" value={breakEvenUnits > 0 ? breakEvenUnits.toLocaleString() : '—'} sub="Monthly transactions" />
            <KpiCard label="Confidence" value={confidence} sub="Analysis confidence score" />
          </div>

          {/* SECTION B: Strengths & Risks */}
          {(orchestratorReport.shared_synergies?.length > 0 || orchestratorReport.consolidated_risks?.length > 0) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {orchestratorReport.shared_synergies?.length > 0 && (
                <div className="bg-nexus-card border border-nexus-border rounded-xl p-5">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-3">
                    <CheckCircle2 size={14} className="text-emerald-500" /> Business Strengths
                  </h3>
                  <ul className="space-y-2">
                    {(orchestratorReport.shared_synergies || []).map((s, i) => (
                      <li key={i} className="flex items-start gap-2 text-xs text-nexus-secondary">
                        <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 mt-1.5 flex-shrink-0" />
                        <span>{typeof s === 'string' ? s : s?.description || s?.title || s?.synergy || 'Identified synergy'}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {orchestratorReport.consolidated_risks?.length > 0 && (
                <div className="bg-nexus-card border border-nexus-border rounded-xl p-5">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-3">
                    <AlertCircle size={14} className="text-amber-500" /> Key Risks
                  </h3>
                  <ul className="space-y-2">
                    {(orchestratorReport.consolidated_risks || []).slice(0, 6).map((r, i) => {
                      const severity = r.severity?.toLowerCase() || 'medium';
                      const badgeColor = severity === 'high' || severity === 'critical' ? 'red' : severity === 'medium' ? 'amber' : 'gray';
                      const riskTitle = r.risk_name || r.risk_title || r.risk_description || (typeof r === 'string' ? r : 'Identified Risk');
                      return (
                        <li key={i} className="flex items-start gap-2 text-xs text-nexus-secondary">
                          <span className="w-1.5 h-1.5 rounded-full bg-amber-400 mt-1.5 flex-shrink-0" />
                          <div className="flex-1 min-w-0">
                            <span className="text-nexus-primary font-medium">{riskTitle}</span>
                            {r.severity && (
                              <span className="ml-2">
                                <Badge text={r.severity} color={badgeColor} />
                              </span>
                            )}
                            {r.mitigation && (
                              <p className="text-[11px] text-nexus-secondary mt-0.5">{r.mitigation}</p>
                            )}
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              )}
            </div>
          )}
        </>
      ) : ['RUNNING', 'IN_PROGRESS', 'PENDING', 'PENDING_DISPATCH'].includes(data.status) ? (
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-10 text-center space-y-4 shadow-sm">
          <Loader2 size={36} className="mx-auto animate-spin text-nexus-accent" />
          <div>
            <h3 className="text-base font-bold text-nexus-primary">Analysis In Progress</h3>
            <p className="text-xs text-nexus-secondary mt-1 max-w-md mx-auto leading-relaxed">
              Our specialist AI agents are actively evaluating market dynamics, competitor positioning, financial models, and operational regulations. This page updates automatically.
            </p>
          </div>
          <div className="flex items-center justify-center gap-2 text-xs text-nexus-secondary pt-2">
            <RefreshCw size={12} className="animate-spin text-nexus-secondary" />
            <span>Checking for live updates...</span>
          </div>
        </div>
      ) : (
        /* No orchestration run yet — show run button */
        <div className="bg-nexus-card border-2 border-dashed border-nexus-border rounded-xl p-10 text-center space-y-4">
          <Sparkles size={32} className="mx-auto text-nexus-secondary" />
          <div>
            <h3 className="text-base font-bold text-nexus-primary">No Analysis Yet</h3>
            <p className="text-xs text-nexus-secondary mt-1 max-w-sm mx-auto">
              The full multi-agent analysis hasn't been run for this investigation yet.
            </p>
          </div>
          <button
            onClick={handleRerun}
            disabled={rerunning}
            className="inline-flex items-center gap-2 bg-nexus-primary text-white text-sm font-bold px-6 py-2.5 rounded-lg hover:bg-black transition-colors disabled:opacity-50"
          >
            {rerunning ? <Loader2 size={14} className="animate-spin" /> : <Sparkles size={14} />}
            {rerunning ? 'Analysing…' : 'Analyse My Business'}
          </button>
        </div>
      )}

      {/* ── SECTION C: Detailed Tabs ──────────────────────────────────────── */}
      {(marketReport || competitorReport || financialReport || operationalReport) && (
        <div className="bg-nexus-card border border-nexus-border rounded-xl overflow-hidden shadow-sm">
          <SectionTab tabs={TABS} active={activeTab} setActive={setActiveTab} />

          <div className="p-6">
            {/* ── MARKET TAB ─────────────────────────────────────────────── */}
            {activeTab === 'market' && (
              <div className="space-y-6">
                {marketReport ? (
                  <>
                    <div className="p-4 bg-nexus-bg rounded-xl border border-nexus-border">
                      <p className="text-xs font-semibold text-nexus-secondary uppercase tracking-wider mb-1">Market Assessment</p>
                      <p className="text-sm text-nexus-primary leading-relaxed">{marketReport.executive_summary}</p>
                      <div className="flex flex-wrap gap-4 mt-2 text-xs text-nexus-secondary">
                        <span>Opportunity Score: <strong className="text-nexus-primary">{(Number(marketReport.overall_opportunity_score) * 100).toFixed(0)}%</strong></span>
                        <span>Confidence: <strong className="text-nexus-primary">{marketReport.confidence_rationale}</strong></span>
                      </div>
                    </div>

                    {/* TAM / SAM / SOM */}
                    {tamSamSomData.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-4">
                          <DollarSign size={14} className="text-nexus-accent" /> Market Size (TAM / SAM / SOM)
                        </h4>
                        <div className="grid grid-cols-3 gap-4 mb-4">
                          <div className="p-4 bg-white border border-nexus-border rounded-xl text-center">
                            <p className="text-[10px] text-nexus-secondary font-semibold uppercase">Total Addressable</p>
                            <p className="text-xl font-bold text-nexus-primary mt-1">{fmt(marketReport.market_sizing.tam?.value)}</p>
                            <p className="text-[10px] text-nexus-secondary mt-1">{marketReport.market_sizing.tam?.formula}</p>
                          </div>
                          <div className="p-4 bg-white border border-nexus-border rounded-xl text-center">
                            <p className="text-[10px] text-nexus-secondary font-semibold uppercase">Serviceable Available</p>
                            <p className="text-xl font-bold text-nexus-primary mt-1">{fmt(marketReport.market_sizing.sam?.value)}</p>
                            <p className="text-[10px] text-nexus-secondary mt-1">{marketReport.market_sizing.sam?.formula}</p>
                          </div>
                          <div className="p-4 bg-white border border-emerald-200 bg-emerald-50 rounded-xl text-center">
                            <p className="text-[10px] text-emerald-700 font-semibold uppercase">Your Obtainable Market</p>
                            <p className="text-xl font-bold text-emerald-700 mt-1">{fmt(marketReport.market_sizing.som?.value)}</p>
                            <p className="text-[10px] text-emerald-600 mt-1">{marketReport.market_sizing.som?.formula}</p>
                          </div>
                        </div>
                        <ResponsiveContainer width="100%" height={160}>
                          <BarChart data={tamSamSomData} margin={{ top: 0, right: 0, left: 0, bottom: 0 }}>
                            <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                            <YAxis tickFormatter={(v) => fmt(v, '$')} tick={{ fontSize: 10 }} />
                            <Tooltip formatter={(v) => fmt(v)} />
                            <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                              {tamSamSomData.map((_, i) => (
                                <Cell key={i} fill={CHART_COLORS[i]} />
                              ))}
                            </Bar>
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}

                    {/* Customer Segments */}
                    {Array.isArray(marketReport.customer_segments) && marketReport.customer_segments.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-3">
                          <Users size={14} className="text-nexus-accent" /> Customer Segments
                        </h4>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                          {marketReport.customer_segments.map((seg, i) => (
                            <div key={i} className="p-4 bg-white border border-nexus-border rounded-xl">
                              <p className="text-xs font-bold text-nexus-primary">{seg.segment_name}</p>
                              <p className="text-xs text-nexus-secondary mt-1">{seg.description}</p>
                              {Array.isArray(seg.core_needs) && seg.core_needs.length > 0 && (
                                <div className="mt-2 flex flex-wrap gap-1">
                                  {seg.core_needs.slice(0, 4).map((n, j) => (
                                    <span key={j} className="text-[10px] px-1.5 py-0.5 rounded bg-nexus-bg border border-nexus-border text-nexus-secondary">
                                      {typeof n === 'string' ? n : n?.need || n?.name || 'Need'}
                                    </span>
                                  ))}
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="p-8 text-center text-sm text-nexus-secondary">
                    Market analysis data not available yet.
                  </div>
                )}
              </div>
            )}

            {/* ── COMPETITOR TAB ─────────────────────────────────────────── */}
            {activeTab === 'competitor' && (
              <div className="space-y-6">
                {competitorReport ? (
                  <>
                    <div className="p-4 bg-nexus-bg rounded-xl border border-nexus-border">
                      <p className="text-xs font-semibold text-nexus-secondary uppercase tracking-wider mb-1">Competitive Overview</p>
                      <p className="text-sm text-nexus-primary leading-relaxed">{competitorReport.executive_summary}</p>
                      <div className="flex flex-wrap gap-4 mt-2 text-xs text-nexus-secondary">
                        <span>Threat Level: <strong className="text-amber-600">{competitorReport.overall_competitive_threat_level}</strong></span>
                        <span>Strategic Verdict: <strong className="text-nexus-primary">{competitorReport.strategic_verdict}</strong></span>
                        <span>{competitors.length} competitors profiled</span>
                      </div>
                    </div>

                    {/* Competitor table */}
                    {competitors.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3">
                          Competitor Profiles
                        </h4>
                        <div className="overflow-x-auto rounded-xl border border-nexus-border">
                          <table className="w-full text-xs">
                            <thead className="bg-nexus-bg">
                              <tr>
                                {['Name', 'Type', 'Positioning', 'Price', 'Strengths'].map((h) => (
                                  <th key={h} className="text-left px-4 py-2.5 text-nexus-secondary font-semibold uppercase tracking-wider border-b border-nexus-border">{h}</th>
                                ))}
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-nexus-border bg-white">
                              {competitors.map((c, i) => (
                                <tr key={i} className="hover:bg-nexus-bg transition-colors">
                                  <td className="px-4 py-3 font-semibold text-nexus-primary">{c.name}</td>
                                  <td className="px-4 py-3">
                                    <Badge text={c.competitor_type || 'Direct'} color="gray" />
                                  </td>
                                  <td className="px-4 py-3 text-nexus-secondary max-w-xs">{c.market_positioning}</td>
                                  <td className="px-4 py-3 font-medium text-nexus-primary">
                                    {c.price_range?.typical_price ? `$${Number(c.price_range.typical_price).toFixed(2)}` : '—'}
                                  </td>
                                  <td className="px-4 py-3 text-nexus-secondary">
                                    {Array.isArray(c.strengths)
                                      ? c.strengths.slice(0, 2).map((s) => (typeof s === 'string' ? s : s?.title || s?.strength || JSON.stringify(s))).join(', ')
                                      : typeof c.strengths === 'string'
                                      ? c.strengths
                                      : '—'}
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )}

                    {/* Competitor Price Chart */}
                    {competitorPriceData.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3">Competitor Pricing Comparison</h4>
                        <ResponsiveContainer width="100%" height={180}>
                          <BarChart data={competitorPriceData} layout="vertical" margin={{ top: 0, right: 20, left: 0, bottom: 0 }}>
                            <XAxis type="number" tick={{ fontSize: 10 }} tickFormatter={(v) => `$${v}`} />
                            <YAxis type="category" dataKey="name" tick={{ fontSize: 10 }} width={140} />
                            <Tooltip formatter={(v) => `$${v}`} />
                            <Bar dataKey="price" radius={[0, 4, 4, 0]} fill="#111827" />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}

                    {/* Market Gaps */}
                    {Array.isArray(competitorReport.market_gaps) && competitorReport.market_gaps.length > 0 && (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                          <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3">Market Opportunities</h4>
                          <div className="space-y-2">
                            {competitorReport.market_gaps.map((gap, i) => (
                              <div key={i} className="p-3 bg-emerald-50 border border-emerald-200 rounded-xl">
                                <p className="text-xs font-semibold text-emerald-800">{gap.title}</p>
                                <p className="text-xs text-emerald-700 mt-0.5">{gap.description}</p>
                              </div>
                            ))}
                          </div>
                        </div>
                        {Array.isArray(competitorReport.differentiation_strategies) && competitorReport.differentiation_strategies.length > 0 && (
                          <div>
                            <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3">How to Stand Out</h4>
                            <div className="space-y-2">
                              {competitorReport.differentiation_strategies.map((s, i) => (
                                <div key={i} className="p-3 bg-blue-50 border border-blue-200 rounded-xl">
                                  <p className="text-xs font-semibold text-blue-800">{s.title}</p>
                                  <p className="text-xs text-blue-700 mt-0.5">{s.description}</p>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}
                  </>
                ) : (
                  <div className="p-8 text-center text-sm text-nexus-secondary">
                    Competitor analysis data not available yet.
                  </div>
                )}
              </div>
            )}

            {/* ── FINANCIAL TAB ──────────────────────────────────────────── */}
            {activeTab === 'financial' && (
              <div className="space-y-6">
                {financialReport ? (
                  <>
                    <div className="p-4 bg-nexus-bg rounded-xl border border-nexus-border">
                      <p className="text-xs font-semibold text-nexus-secondary uppercase tracking-wider mb-1">Financial Assessment</p>
                      <p className="text-sm text-nexus-primary leading-relaxed">{financialReport.executive_summary}</p>
                      <div className="flex flex-wrap gap-4 mt-2 text-xs text-nexus-secondary">
                        <span>Viability: <strong className={financialReport.overall_financial_viability_verdict === 'VIABLE' ? 'text-emerald-700' : 'text-amber-600'}>{financialReport.overall_financial_viability_verdict}</strong></span>
                        <span>Capital Adequacy: <strong className="text-nexus-primary">{financialReport.capital_adequacy_assessment}</strong></span>
                      </div>
                    </div>

                    {/* Key return metrics */}
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                      <div className="p-4 bg-white border border-nexus-border rounded-xl">
                        <p className="text-[10px] font-semibold text-nexus-secondary uppercase">NPV (3-yr)</p>
                        <p className={`text-lg font-bold mt-1 ${Number(financialReport.returns?.net_present_value) >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                          {fmt(financialReport.returns?.net_present_value)}
                        </p>
                        <p className="text-[10px] text-nexus-secondary">Discount: {fmtPct(financialReport.returns?.discount_rate_annual)}</p>
                      </div>
                      <div className="p-4 bg-white border border-nexus-border rounded-xl">
                        <p className="text-[10px] font-semibold text-nexus-secondary uppercase">3-Year ROI</p>
                        <p className="text-lg font-bold text-nexus-primary mt-1">
                          {financialReport.returns?.roi_three_year_percentage != null ? `${Number(financialReport.returns.roi_three_year_percentage).toFixed(1)}%` : '—'}
                        </p>
                        <p className="text-[10px] text-nexus-secondary">Cumulative return</p>
                      </div>
                      <div className="p-4 bg-white border border-nexus-border rounded-xl">
                        <p className="text-[10px] font-semibold text-nexus-secondary uppercase">IRR</p>
                        <p className="text-lg font-bold text-nexus-primary mt-1">
                          {financialReport.returns?.internal_rate_of_return != null ? fmtPct(financialReport.returns.internal_rate_of_return) : '—'}
                        </p>
                        <p className="text-[10px] text-nexus-secondary">Annualised</p>
                      </div>
                      <div className="p-4 bg-white border border-nexus-border rounded-xl">
                        <p className="text-[10px] font-semibold text-nexus-secondary uppercase">Payback Period</p>
                        <p className="text-lg font-bold text-nexus-primary mt-1">
                          {financialReport.returns?.payback_period_months != null ? `${financialReport.returns.payback_period_months} mo` : '—'}
                        </p>
                        <p className="text-[10px] text-nexus-secondary">Break-even recovery</p>
                      </div>
                    </div>

                    {/* Revenue vs Expenses chart */}
                    {revVsExpData.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3">Revenue vs Operating Expenses</h4>
                        <ResponsiveContainer width="100%" height={200}>
                          <BarChart data={revVsExpData} margin={{ top: 0, right: 0, left: 0, bottom: 0 }}>
                            <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                            <YAxis tickFormatter={(v) => fmt(v)} tick={{ fontSize: 10 }} />
                            <Tooltip formatter={(v) => fmt(v)} />
                            <Legend wrapperStyle={{ fontSize: '11px' }} />
                            <Bar dataKey="Revenue" fill="#10B981" radius={[4, 4, 0, 0]} />
                            <Bar dataKey="Expenses" fill="#EF4444" radius={[4, 4, 0, 0]} />
                          </BarChart>
                        </ResponsiveContainer>
                      </div>
                    )}

                    {/* CAPEX + OPEX side by side */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      {capexData.length > 0 && (
                        <div>
                          <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-2">
                            Start-Up Costs — {fmt(financialReport.capex?.total_capex)}
                          </h4>
                          <ResponsiveContainer width="100%" height={160}>
                            <PieChart>
                              <Pie data={capexData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={65} label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`} labelLine={false}>
                                {capexData.map((_, i) => (
                                  <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                                ))}
                              </Pie>
                              <Tooltip formatter={(v) => fmt(v)} />
                            </PieChart>
                          </ResponsiveContainer>
                          <div className="mt-2 space-y-1">
                            {(financialReport?.capex?.items || []).map((item, i) => (
                              <div key={i} className="flex justify-between text-xs py-1 border-b border-nexus-border/50">
                                <span className="text-nexus-secondary">{item.category}</span>
                                <span className="font-medium text-nexus-primary">{fmt(item.amount)}</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {expenseData.length > 0 && (
                        <div>
                          <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-2">
                            Monthly Expenses — {fmt(monthlyOpex)}
                          </h4>
                          <ResponsiveContainer width="100%" height={160}>
                            <PieChart>
                              <Pie data={expenseData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={65} label={({ name, percent }) => `${(percent * 100).toFixed(0)}%`} labelLine={false}>
                                {expenseData.map((_, i) => (
                                  <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                                ))}
                              </Pie>
                              <Tooltip formatter={(v) => fmt(v)} />
                            </PieChart>
                          </ResponsiveContainer>
                          <div className="mt-2 space-y-1">
                            {financialReport.opex?.items?.map((item, i) => (
                              <div key={i} className="flex justify-between text-xs py-1 border-b border-nexus-border/50">
                                <span className="text-nexus-secondary">{item.category}</span>
                                <span className="font-medium text-nexus-primary">{fmt(item.monthly_amount)}/mo</span>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Revenue scenarios */}
                    {revScenarios.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary mb-3">Revenue Scenarios</h4>
                        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                          {revScenarios.map((s, i) => {
                            const sMonthly = Number(s?.monthly_revenue ?? (s?.annual_revenue ? Number(s.annual_revenue) / 12 : (Number(s?.selling_price_per_unit || 0) * Number(s?.monthly_units_or_subscribers || 0))));
                            const sAnnual = Number(s?.annual_revenue ?? (sMonthly * 12));
                            return (
                              <div key={i} className="p-3 bg-white border border-nexus-border rounded-xl">
                                <p className="text-[10px] font-semibold text-nexus-secondary uppercase">{s?.scenario_name?.replace(/_/g, ' ') || `Scenario ${i + 1}`}</p>
                                <p className="text-base font-bold text-nexus-primary mt-1">{fmt(sMonthly)}/mo</p>
                                <p className="text-[10px] text-nexus-secondary">Annual: {fmt(sAnnual)}</p>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="p-8 text-center text-sm text-nexus-secondary">
                    Financial analysis data not available yet.
                  </div>
                )}
              </div>
            )}

            {/* ── OPERATIONS & REGULATIONS TAB ───────────────────────────── */}
            {activeTab === 'operations' && (
              <div className="space-y-6">
                {operationalReport ? (
                  <>
                    <div className="p-4 bg-nexus-bg rounded-xl border border-nexus-border">
                      <p className="text-xs font-semibold text-nexus-secondary uppercase tracking-wider mb-1">Operational Assessment</p>
                      <p className="text-sm text-nexus-primary leading-relaxed">{operationalReport.executive_summary}</p>
                      <div className="flex flex-wrap gap-4 mt-2 text-xs text-nexus-secondary">
                        <span>Verdict: <strong className="text-nexus-primary">{operationalReport.operational_verdict}</strong></span>
                        <span>Complexity: <strong className="text-nexus-primary">{operationalReport.operational_complexity}</strong></span>
                      </div>
                    </div>

                    {/* Regulatory Checklist */}
                    {((Array.isArray(operationalReport.regulatory_compliance) ? operationalReport.regulatory_compliance : operationalReport.regulatory_compliance?.requirements) || []).length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-3">
                          <Shield size={14} className="text-nexus-accent" /> Licences & Regulatory Requirements
                        </h4>
                        <div className="overflow-x-auto rounded-xl border border-nexus-border">
                          <table className="w-full text-xs">
                            <thead className="bg-nexus-bg">
                              <tr>
                                {['Requirement', 'Authority', 'Mandatory', 'Status'].map((h) => (
                                  <th key={h} className="text-left px-4 py-2.5 text-nexus-secondary font-semibold uppercase tracking-wider border-b border-nexus-border">{h}</th>
                                ))}
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-nexus-border bg-white">
                              {(Array.isArray(operationalReport.regulatory_compliance) ? operationalReport.regulatory_compliance : operationalReport.regulatory_compliance?.requirements || []).map((req, i) => (
                                <tr key={i} className="hover:bg-nexus-bg">
                                  <td className="px-4 py-3 font-medium text-nexus-primary">{req.requirement_name}</td>
                                  <td className="px-4 py-3 text-nexus-secondary">{req.regulatory_authority || req.issuing_authority}</td>
                                  <td className="px-4 py-3">
                                    <Badge text={req.applicability || (req.is_mandatory ? 'Required' : 'Optional')} color={req.applicability === 'MANDATORY' || req.is_mandatory ? 'red' : 'gray'} />
                                  </td>
                                  <td className="px-4 py-3">
                                    <Badge text={req.compliance_status || (req.applicability === 'MANDATORY' ? 'Required' : 'Applicable')} color={req.compliance_status === 'COMPLIANT' ? 'green' : 'amber'} />
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    )}

                    {/* Workforce */}
                    {Array.isArray(operationalReport.workforce?.roles) && operationalReport.workforce.roles.length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-3">
                          <Users size={14} className="text-nexus-accent" /> Team & Workforce
                        </h4>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                          {operationalReport.workforce.roles.map((role, i) => (
                            <div key={i} className="p-3 bg-white border border-nexus-border rounded-xl flex justify-between items-start">
                              <div>
                                <p className="text-xs font-semibold text-nexus-primary">{role.role_title}</p>
                                <p className="text-[10px] text-nexus-secondary mt-0.5">{role.headcount} × {role.employment_type}</p>
                              </div>
                              <p className="text-xs font-bold text-nexus-primary">{fmt(role.monthly_salary_per_person || role.monthly_cost_usd)}/mo</p>
                            </div>
                          ))}
                        </div>
                        {(operationalReport.workforce.total_monthly_payroll || operationalReport.workforce.total_monthly_payroll_usd) && (
                          <p className="text-xs text-nexus-secondary mt-2 text-right">
                            Total Monthly Payroll: <strong className="text-nexus-primary">{fmt(operationalReport.workforce.total_monthly_payroll || operationalReport.workforce.total_monthly_payroll_usd)}</strong>
                          </p>
                        )}
                      </div>
                    )}

                    {/* Launch Roadmap */}
                    {((Array.isArray(operationalReport.launch_roadmap) ? operationalReport.launch_roadmap : operationalReport.launch_roadmap?.milestones) || []).length > 0 && (
                      <div>
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-3">
                          <Activity size={14} className="text-nexus-accent" /> Launch Roadmap
                        </h4>
                        <div className="relative">
                          <div className="absolute left-4 top-0 bottom-0 w-px bg-nexus-border" />
                          <div className="space-y-3 pl-10">
                            {(Array.isArray(operationalReport.launch_roadmap) ? operationalReport.launch_roadmap : operationalReport.launch_roadmap?.milestones || []).map((m, i) => (
                              <div key={i} className="relative">
                                <div className="absolute -left-6 top-1 w-3 h-3 rounded-full bg-nexus-primary border-2 border-white" />
                                <div className="p-3 bg-white border border-nexus-border rounded-xl">
                                  <div className="flex justify-between items-start">
                                    <p className="text-xs font-semibold text-nexus-primary">{m.name || m.milestone_name}</p>
                                    <span className="text-[10px] text-nexus-secondary">{m.target_date || (m.estimated_duration_weeks ? `${m.estimated_duration_weeks} weeks` : `Phase ${m.phase_number || i + 1}`)}</span>
                                  </div>
                                  {m.description && <p className="text-[10px] text-nexus-secondary mt-1">{m.description}</p>}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Facility summary */}
                    {(operationalReport.infrastructure || operationalReport.facility) && (
                      <div className="p-4 bg-white border border-nexus-border rounded-xl">
                        <h4 className="text-xs font-bold uppercase tracking-wider text-nexus-primary flex items-center gap-2 mb-2">
                          <MapPin size={14} className="text-nexus-accent" /> Facility Requirements
                        </h4>
                        <div className="grid grid-cols-2 gap-3 text-xs">
                          <div><span className="text-nexus-secondary">Type: </span><strong>{(operationalReport.infrastructure || operationalReport.facility).facility_type || 'Commercial'}</strong></div>
                          <div><span className="text-nexus-secondary">Size: </span><strong>{(operationalReport.infrastructure || operationalReport.facility).space_requirement_sqft || (operationalReport.infrastructure || operationalReport.facility).size_sqft || 1200} sq ft</strong></div>
                          <div><span className="text-nexus-secondary">Monthly Rent: </span><strong>{fmt((operationalReport.infrastructure || operationalReport.facility).estimated_monthly_facility_cost || (operationalReport.infrastructure || operationalReport.facility).monthly_lease_usd || 1800)}</strong></div>
                          <div><span className="text-nexus-secondary">Suitability: </span><strong>{(operationalReport.infrastructure || operationalReport.facility).location_suitability || 'High-Footfall Commercial Retail'}</strong></div>
                        </div>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="p-8 text-center text-sm text-nexus-secondary">
                    Operational analysis data not available yet.
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      {/* ── Level 3: Technical Detail (expandable) ────────────────────────── */}
      {orchestratorReport && (
        <div className="space-y-3">
          {conflicts.length > 0 && (
            <Expandable title={`Cross-Agent Discrepancies (${conflicts.length})`}>
              <div className="space-y-2">
                {conflicts.map((c, i) => (
                  <div key={i} className="p-3 bg-nexus-bg border border-nexus-border rounded-xl">
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-semibold text-nexus-primary">{c.conflict_type}</span>
                      <Badge text={c.severity} color={c.severity === 'HIGH' ? 'red' : 'amber'} />
                    </div>
                    <p className="text-xs text-nexus-secondary mt-1">{c.description}</p>
                  </div>
                ))}
              </div>
            </Expandable>
          )}

          {Array.isArray(orchestratorReport.action_plan_milestones) && orchestratorReport.action_plan_milestones.length > 0 && (
            <Expandable title="Strategic Action Plan">
              <ol className="space-y-3">
                {orchestratorReport.action_plan_milestones.map((m, i) => {
                  const mTitle = m.milestone || m.name || m.title || (typeof m === 'string' ? m : `Milestone ${i + 1}`);
                  const approvalsStr = m.approvals
                    ? Array.isArray(m.approvals)
                      ? m.approvals.map((a) => (typeof a === 'string' ? a : a?.title || a?.name || JSON.stringify(a))).join(', ')
                      : String(m.approvals)
                    : null;
                  return (
                    <li key={i} className="flex items-start gap-3 text-xs">
                      <span className="w-5 h-5 rounded-full bg-nexus-primary text-white flex items-center justify-center font-bold text-[10px] flex-shrink-0 mt-0.5">{i + 1}</span>
                      <div className="flex-1 min-w-0">
                        <span className="text-nexus-primary font-semibold">{mTitle}</span>
                        {(m.duration_weeks || m.responsible || approvalsStr) && (
                          <div className="flex flex-wrap gap-2 text-[11px] text-nexus-secondary mt-0.5">
                            {m.responsible && <span>Lead: <strong>{m.responsible}</strong></span>}
                            {m.duration_weeks && <span>• Duration: <strong>{m.duration_weeks} wks</strong></span>}
                            {approvalsStr && <span>• Approvals: <strong>{approvalsStr}</strong></span>}
                          </div>
                        )}
                      </div>
                    </li>
                  );
                })}
              </ol>
            </Expandable>
          )}

          <Expandable title="Technical Investigation Details">
            <div className="space-y-2 text-xs text-nexus-secondary">
              <div>Reference: <span className="font-mono text-nexus-primary">{data.investigation_reference || data.investigation_id?.slice(0, 8)}</span></div>
              <div>Investment: <strong className="text-nexus-primary">${Number(business_input.available_investment || 0).toLocaleString()} USD</strong></div>
              <div>Target Audience: <strong className="text-nexus-primary">{business_input.target_audience || '—'}</strong></div>
            </div>
          </Expandable>
        </div>
      )}
    </div>
  );
}
