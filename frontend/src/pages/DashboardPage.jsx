import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  Sparkles, 
  CheckCircle2, 
  Clock, 
  TrendingUp, 
  Lightbulb, 
  MapPin, 
  ArrowRight,
  Briefcase
} from 'lucide-react';
import api from '../services/api';

const STATUS_CONFIG = {
  COMPLETED: { 
    label: 'Completed', 
    badgeClass: 'bg-emerald-50 text-emerald-700 border border-emerald-200' 
  },
  IN_PROGRESS: { 
    label: 'In Progress', 
    badgeClass: 'bg-blue-50 text-blue-700 border border-blue-200' 
  },
  PENDING: { 
    label: 'Pending', 
    badgeClass: 'bg-gray-100 text-gray-600 border border-gray-200' 
  },
  FAILED: { 
    label: 'Needs Attention', 
    badgeClass: 'bg-red-50 text-red-700 border border-red-200' 
  },
};

function StatusBadge({ status }) {
  const cfg = STATUS_CONFIG[status?.toUpperCase()] || STATUS_CONFIG.PENDING;
  return (
    <span className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full tracking-wide ${cfg.badgeClass}`}>
      {cfg.label}
    </span>
  );
}

export default function DashboardPage() {
  const [investigations, setInvestigations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/investigations')
      .then((res) => {
        setInvestigations(res.data || []);
      })
      .catch((err) => {
        console.error('Could not fetch investigations', err);
      })
      .finally(() => setLoading(false));
  }, []);

  const totalAnalyses = investigations.length;
  const completedCount = investigations.filter((i) => i.status?.toUpperCase() === 'COMPLETED').length;
  const inProgressCount = investigations.filter((i) => i.status?.toUpperCase() === 'IN_PROGRESS').length;
  
  // Genuine backend metric: total findings recorded across all investigations
  const totalFindingsCount = investigations.reduce(
    (acc, item) => acc + (item.total_findings_count || 0), 
    0
  );

  return (
    <div className="space-y-8 max-w-6xl mx-auto pb-12">
      {/* ── Main Dashboard Header ────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-1">
        <div>
          <div className="text-[11px] font-bold uppercase tracking-wider text-nexus-secondary mb-1">
            NEXUS • Business Intelligence
          </div>
          <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">
            Business Intelligence Dashboard
          </h1>
          <p className="text-sm text-nexus-secondary mt-1">
            AI-powered feasibility analysis for your business ideas.
          </p>
        </div>

        <Link
          to="/investigations/new"
          className="inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-bold px-5 py-2.5 rounded-xl shadow-sm hover:bg-black transition-colors self-start sm:self-auto"
        >
          <Sparkles size={14} className="text-nexus-accent" />
          Analyse My Business
        </Link>
      </div>

      {/* ── Business-Focused KPI Cards ───────────────────────────────────── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* KPI 1: Total Analyses */}
        <div className="bg-nexus-card border border-nexus-border p-5 rounded-xl shadow-xs">
          <span className="text-[11px] text-nexus-secondary uppercase tracking-wider font-semibold">
            Total Analyses
          </span>
          <p className="text-3xl font-extrabold text-nexus-primary mt-2">
            {totalAnalyses}
          </p>
          <span className="text-[11px] text-nexus-secondary block mt-1">
            Business opportunities evaluated
          </span>
        </div>

        {/* KPI 2: Completed Analyses */}
        <div className="bg-nexus-card border border-nexus-border p-5 rounded-xl shadow-xs">
          <span className="text-[11px] text-nexus-secondary uppercase tracking-wider font-semibold">
            Completed Analyses
          </span>
          <p className="text-3xl font-extrabold text-emerald-600 mt-2">
            {completedCount}
          </p>
          <span className="text-[11px] text-nexus-secondary block mt-1">
            Full feasibility reports ready
          </span>
        </div>

        {/* KPI 3: In Progress */}
        <div className="bg-nexus-card border border-nexus-border p-5 rounded-xl shadow-xs">
          <span className="text-[11px] text-nexus-secondary uppercase tracking-wider font-semibold">
            In Progress
          </span>
          <p className="text-3xl font-extrabold text-blue-600 mt-2">
            {inProgressCount}
          </p>
          <span className="text-[11px] text-nexus-secondary block mt-1">
            Under active evaluation
          </span>
        </div>

        {/* KPI 4: Business Insights Generated */}
        <div className="bg-nexus-card border border-nexus-border p-5 rounded-xl shadow-xs">
          <span className="text-[11px] text-nexus-secondary uppercase tracking-wider font-semibold">
            Business Insights Generated
          </span>
          <p className="text-3xl font-extrabold text-nexus-primary mt-2">
            {totalFindingsCount}
          </p>
          <span className="text-[11px] text-nexus-secondary block mt-1">
            Verified strategic findings
          </span>
        </div>
      </div>

      {/* ── Your Business Analyses List ──────────────────────────────────── */}
      <div className="bg-nexus-card border border-nexus-border rounded-xl overflow-hidden shadow-xs">
        <div className="px-6 py-4 border-b border-nexus-border flex justify-between items-center bg-nexus-card">
          <div>
            <h2 className="text-sm font-bold text-nexus-primary uppercase tracking-wider">
              Your Business Analyses
            </h2>
            <p className="text-xs text-nexus-secondary mt-0.5">
              Review feasibility assessments, financial models, and strategic recommendations
            </p>
          </div>
          <span className="text-xs font-medium text-nexus-secondary bg-nexus-bg px-2.5 py-1 rounded-md border border-nexus-border">
            {totalAnalyses} total
          </span>
        </div>

        {loading ? (
          <div className="p-12 text-center text-sm text-nexus-secondary">
            Loading your business evaluations…
          </div>
        ) : investigations.length === 0 ? (
          <div className="p-16 text-center max-w-sm mx-auto">
            <div className="w-14 h-14 rounded-full bg-nexus-bg flex items-center justify-center mx-auto mb-4 text-nexus-secondary border border-nexus-border">
              <Sparkles size={22} className="text-nexus-accent" />
            </div>
            <h3 className="font-bold text-nexus-primary text-base">
              Ready to evaluate your first business?
            </h3>
            <p className="text-xs text-nexus-secondary mt-2 leading-relaxed">
              Enter your venture idea and investment budget. NEXUS will generate a comprehensive market, competitive, financial, and operational feasibility report.
            </p>
            <Link
              to="/investigations/new"
              className="mt-5 inline-flex items-center gap-2 bg-nexus-primary text-white text-xs font-bold px-5 py-2.5 rounded-xl hover:bg-black transition-colors"
            >
              <Sparkles size={14} className="text-nexus-accent" />
              Analyse My Business
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-nexus-border">
            {investigations.map((item) => {
              const statusUp = item.status?.toUpperCase() || 'PENDING';
              return (
                <div
                  key={item.investigation_id}
                  className="px-6 py-4.5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-nexus-bg transition-colors group"
                >
                  <div className="flex items-start gap-3.5 min-w-0">
                    <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 mt-0.5 ${
                      statusUp === 'COMPLETED'
                        ? 'bg-emerald-50 text-emerald-600 border border-emerald-100'
                        : statusUp === 'IN_PROGRESS'
                        ? 'bg-blue-50 text-blue-600 border border-blue-100'
                        : 'bg-nexus-bg border border-nexus-border text-nexus-secondary'
                    }`}>
                      {statusUp === 'COMPLETED' ? (
                        <CheckCircle2 size={18} />
                      ) : statusUp === 'IN_PROGRESS' ? (
                        <TrendingUp size={18} />
                      ) : (
                        <Clock size={18} />
                      )}
                    </div>

                    <div className="min-w-0">
                      <div className="flex items-center gap-2 flex-wrap">
                        <h4 className="font-bold text-sm text-nexus-primary">
                          {item.business_input?.idea_name || item.business_name || 'Business Analysis'}
                        </h4>
                        <span className="text-xs text-nexus-secondary font-medium">
                          • {item.business_input?.business_category || item.business_category || 'General Business'}
                        </span>
                      </div>

                      <div className="flex items-center gap-3 text-xs text-nexus-secondary mt-1 flex-wrap">
                        <span className="flex items-center gap-1">
                          <MapPin size={12} className="text-nexus-secondary/70" />
                          {item.business_input?.target_location || item.target_location || 'Global'}
                        </span>

                        {(item.business_input?.available_investment != null || item.investment_budget != null) && (
                          <span>
                            Investment: <strong className="text-nexus-primary font-semibold">${Number(item.business_input?.available_investment ?? item.investment_budget ?? 0).toLocaleString()} USD</strong>
                          </span>
                        )}

                        {(item.business_input?.expected_scale || item.expected_business_scale) && (
                          <span className="capitalize">
                            Scale: <span className="text-nexus-primary font-medium">{String(item.business_input?.expected_scale || item.expected_business_scale).toLowerCase()}</span>
                          </span>
                        )}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-3.5 flex-shrink-0 self-end sm:self-auto">
                    <StatusBadge status={item.status} />
                    <Link
                      to={`/investigations/${item.investigation_id}`}
                      className="inline-flex items-center gap-1 text-xs font-bold text-nexus-primary hover:text-black group-hover:underline transition-colors whitespace-nowrap px-3 py-1.5 rounded-lg border border-nexus-border bg-white hover:bg-nexus-bg"
                    >
                      View Report
                      <ArrowRight size={12} />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* ── What NEXUS Analyses (4 Core Capabilities) ────────────────────── */}
      <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-xs">
        <div className="mb-4">
          <h3 className="text-xs font-bold uppercase tracking-wider text-nexus-primary">
            What NEXUS Analyses
          </h3>
          <p className="text-xs text-nexus-secondary mt-0.5">
            Four specialized intelligence engines evaluating commercial feasibility in parallel
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-4 bg-nexus-bg border border-nexus-border/60 rounded-xl space-y-2">
            <div className="text-xl">📊</div>
            <h4 className="text-xs font-bold text-nexus-primary">Market & Customers</h4>
            <p className="text-[11px] text-nexus-secondary leading-relaxed">
              Deterministic TAM, SAM, and SOM sizing, customer segments, demand drivers, and addressable volume.
            </p>
          </div>

          <div className="p-4 bg-nexus-bg border border-nexus-border/60 rounded-xl space-y-2">
            <div className="text-xl">🏆</div>
            <h4 className="text-xs font-bold text-nexus-primary">Competitor Landscape</h4>
            <p className="text-[11px] text-nexus-secondary leading-relaxed">
              Real local competitors, pricing benchmarks, market white spaces, and strategic differentiation.
            </p>
          </div>

          <div className="p-4 bg-nexus-bg border border-nexus-border/60 rounded-xl space-y-2">
            <div className="text-xl">💰</div>
            <h4 className="text-xs font-bold text-nexus-primary">Financial Feasibility</h4>
            <p className="text-[11px] text-nexus-secondary leading-relaxed">
              Upfront CAPEX budget, monthly OPEX, 3-year DCF NPV, payback period, and unit break-even threshold.
            </p>
          </div>

          <div className="p-4 bg-nexus-bg border border-nexus-border/60 rounded-xl space-y-2">
            <div className="text-xl">📋</div>
            <h4 className="text-xs font-bold text-nexus-primary">Operations & Regulations</h4>
            <p className="text-[11px] text-nexus-secondary leading-relaxed">
              Local statutory licences, municipal permits, staffing schedules, supply chain, and launch roadmap.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
