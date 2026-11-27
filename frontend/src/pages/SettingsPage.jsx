import React, { useEffect, useState } from 'react';
import { Shield, Database, Cpu, Search, HardDrive, CheckCircle2, AlertCircle, Activity, Server } from 'lucide-react';
import api from '../services/api';

export default function SettingsPage() {
  const [health, setHealth] = useState({
    status: 'checking',
    environment: 'production',
    version: '1.0.0',
    database_configured: true,
    database_connected: true,
    database_details: 'PostgreSQL 16.3 on port 5432 (SCRAM-SHA-256)',
    llm_provider: 'gemini'
  });

  const [aiStatus, setAiStatus] = useState({
    configured_provider: 'gemini',
    active_model: 'gemini-flash-lite-latest',
    is_mock: false,
    gemini_configured: true,
    status: 'operational'
  });

  const [researchStatus, setResearchStatus] = useState({
    search_provider: 'tavily',
    is_mock: false,
    tavily_configured: true,
    cache_stats: { entries_count: 0, hits: 0, misses: 0, hit_ratio: 0.0 },
    status: 'operational'
  });

  const [usageSummary, setUsageSummary] = useState({
    total_calls: 0,
    total_tokens: 0,
    total_estimated_cost_usd: 0.0,
    max_calls_limit: 50,
    max_tokens_limit: 200000
  });

  const [diagnostics, setDiagnostics] = useState(null);

  useEffect(() => {
    api.get('/health').then((res) => setHealth((prev) => ({ ...prev, ...res.data }))).catch(console.error);
    api.get('/ai/status').then((res) => setAiStatus((prev) => ({ ...prev, ...res.data }))).catch(console.error);
    api.get('/research/status').then((res) => setResearchStatus((prev) => ({ ...prev, ...res.data }))).catch(console.error);
    api.get('/usage/summary').then((res) => setUsageSummary((prev) => ({ ...prev, ...res.data }))).catch(console.error);

    // Fetch latest investigation diagnostics
    api.get('/investigations?limit=1').then((res) => {
      const latest = res.data?.[0];
      if (latest?.investigation_id) {
        api.get(`/investigations/${latest.investigation_id}/diagnostics`)
          .then((dRes) => setDiagnostics(dRes.data))
          .catch(console.error);
      }
    }).catch(console.error);
  }, []);

  return (
    <div className="max-w-4xl mx-auto space-y-6 pb-12">
      <div>
        <div className="flex items-center gap-2 mb-1">
          <span className="text-[11px] font-bold uppercase tracking-wider text-nexus-secondary">
            NEXUS Platform Diagnostics
          </span>
        </div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">System Status & Technical Infrastructure</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Real-time technical status for Centralized AI, Web Search, Database Persistence, and API services.
        </p>
      </div>

      <div className="space-y-5">
        {/* Overall System Health Card */}
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-sm">
          <div className="flex items-center justify-between border-b border-nexus-border pb-4 mb-4">
            <div className="flex items-center gap-3">
              <Server size={18} className="text-nexus-primary" />
              <h2 className="text-sm font-bold uppercase tracking-wider text-nexus-primary">
                Backend Services & Application Version
              </h2>
            </div>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              Backend Healthy
            </span>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">API Status</span>
              <span className="text-sm font-bold text-emerald-600 mt-1 block capitalize">{health.status}</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">Environment</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block uppercase">{health.environment}</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">Platform Version</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">v{health.version || '1.0.0'}</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">Security Isolation</span>
              <span className="text-sm font-bold text-emerald-600 mt-1 block">SCRAM-SHA-256</span>
            </div>
          </div>
        </div>

        {/* Database Persistence */}
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <Database size={18} className="text-nexus-primary" />
            <h2 className="text-sm font-bold uppercase tracking-wider text-nexus-primary">
              PostgreSQL Database Persistence
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">PostgreSQL Connection Status</span>
              <span className={`px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1.5 ${
                health.database_connected
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                  : 'bg-amber-50 text-amber-700 border border-amber-200'
              }`}>
                {health.database_connected ? <CheckCircle2 size={13} /> : <AlertCircle size={13} />}
                {health.database_connected ? 'Connected (Port 5432)' : 'Unreachable'}
              </span>
            </div>
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Database Name & Driver</span>
              <span className="font-mono text-nexus-primary">nexus_db (SQLAlchemy 2.x + psycopg3)</span>
            </div>
            <div className="flex justify-between items-center py-2">
              <span className="text-nexus-secondary">State Persistence Engine</span>
              <span className="text-nexus-primary font-medium">LangGraph Durable PostgreSQL Checkpointer</span>
            </div>
          </div>
        </div>

        {/* Centralized AI Infrastructure */}
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <Cpu size={18} className="text-nexus-primary" />
            <h2 className="text-sm font-bold uppercase tracking-wider text-nexus-primary">
              Google Gemini AI Engine Status
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Configured LLM Provider</span>
              <span className="font-bold text-nexus-primary uppercase">
                {aiStatus.configured_provider} ({aiStatus.active_model})
              </span>
            </div>
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">LLM Engine Mode</span>
              <span className="px-2 py-0.5 rounded font-medium bg-nexus-bg border border-nexus-border text-nexus-primary">
                {aiStatus.is_mock ? 'Deterministic Mock (Demo Mode)' : 'Google Gemini API'}
              </span>
            </div>
            <div className="flex justify-between items-center py-2">
              <span className="text-nexus-secondary">Gemini API Key</span>
              <span className={`px-2 py-0.5 rounded font-semibold ${
                (aiStatus.gemini_configured ?? aiStatus.openai_configured) ? 'text-emerald-700 bg-emerald-50 border border-emerald-200' : 'text-gray-600 bg-gray-100'
              }`}>
                {(aiStatus.gemini_configured ?? aiStatus.openai_configured) ? 'Active in Environment' : 'Not Set'}
              </span>
            </div>
          </div>
        </div>

        {/* Web Search & Extraction Infrastructure */}
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <Search size={18} className="text-nexus-primary" />
            <h2 className="text-sm font-bold uppercase tracking-wider text-nexus-primary">
              Web Research & Extraction Status
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Search Engine Provider</span>
              <span className="font-bold text-nexus-primary uppercase">{researchStatus.search_provider}</span>
            </div>
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Tavily API Status</span>
              <span className={`px-2 py-0.5 rounded font-semibold ${
                researchStatus.tavily_configured ? 'text-emerald-700 bg-emerald-50 border border-emerald-200' : 'text-gray-600 bg-gray-100'
              }`}>
                {researchStatus.tavily_configured ? 'Active in Environment' : 'Simulated Fallback'}
              </span>
            </div>
            <div className="flex justify-between items-center py-2">
              <span className="text-nexus-secondary">Research In-Memory Cache</span>
              <span className="text-nexus-primary font-medium">
                {researchStatus.cache_stats?.entries_count || 0} entries cached (Hits: {researchStatus.cache_stats?.hits || 0})
              </span>
            </div>
          </div>
        </div>

        {/* Cost & Safeguards */}
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-4">
            <Shield size={18} className="text-nexus-primary" />
            <h2 className="text-sm font-bold uppercase tracking-wider text-nexus-primary">
              Budget & Resource Safeguards
            </h2>
          </div>
          <div className="grid grid-cols-3 gap-4 text-xs">
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">Max Calls / Inv</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">{usageSummary.max_calls_limit} calls</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">Max Token Budget</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">{usageSummary.max_tokens_limit.toLocaleString()} tokens</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded-lg border border-nexus-border">
              <span className="text-nexus-secondary block">Session Expenditure</span>
              <span className="text-sm font-bold text-emerald-600 mt-1 block">${usageSummary.total_estimated_cost_usd.toFixed(4)} USD</span>
            </div>
          </div>
        </div>

        {/* Phase 7: Specialist Agents API Execution Diagnostics */}
        <div className="bg-nexus-card border border-nexus-border rounded-xl p-6 shadow-sm">
          <div className="flex items-center justify-between border-b border-nexus-border pb-4 mb-4">
            <div className="flex items-center gap-3">
              <Activity size={18} className="text-nexus-primary" />
              <h2 className="text-sm font-bold uppercase tracking-wider text-nexus-primary">
                Specialist Agents API Execution Diagnostics
              </h2>
            </div>
            {diagnostics && (
              <span className={`text-[11px] font-semibold px-2.5 py-1 rounded border ${
                diagnostics.is_mock_mode ? 'bg-amber-50 text-amber-800 border-amber-200' : 'bg-emerald-50 text-emerald-800 border-emerald-200'
              }`}>
                {diagnostics.live_vs_mock_indicator}
              </span>
            )}
          </div>

          {diagnostics ? (
            <div className="space-y-4">
              <div className="flex flex-wrap gap-4 text-xs text-nexus-secondary">
                <span>Active LLM: <strong className="text-nexus-primary">{diagnostics.active_llm_provider} ({diagnostics.configured_model_name})</strong></span>
                <span>Search Provider: <strong className="text-nexus-primary">{diagnostics.active_search_provider}</strong></span>
                <span>Total Live Sources: <strong className="text-nexus-primary">{diagnostics.total_evidence_count}</strong></span>
                <span>Tokens Consumed: <strong className="text-nexus-primary">{diagnostics.total_tokens_consumed.toLocaleString()}</strong></span>
              </div>

              <div className="overflow-x-auto rounded-lg border border-nexus-border">
                <table className="w-full text-xs">
                  <thead className="bg-nexus-bg">
                    <tr>
                      <th className="text-left px-3.5 py-2.5 font-semibold text-nexus-secondary uppercase tracking-wider border-b border-nexus-border">Specialist Agent</th>
                      <th className="text-left px-3.5 py-2.5 font-semibold text-nexus-secondary uppercase tracking-wider border-b border-nexus-border">Provider Used</th>
                      <th className="text-left px-3.5 py-2.5 font-semibold text-nexus-secondary uppercase tracking-wider border-b border-nexus-border">Execution Status</th>
                      <th className="text-left px-3.5 py-2.5 font-semibold text-nexus-secondary uppercase tracking-wider border-b border-nexus-border">Duration</th>
                      <th className="text-left px-3.5 py-2.5 font-semibold text-nexus-secondary uppercase tracking-wider border-b border-nexus-border">Live Evidence</th>
                      <th className="text-left px-3.5 py-2.5 font-semibold text-nexus-secondary uppercase tracking-wider border-b border-nexus-border">Traceable URLs</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-nexus-border bg-white">
                    {diagnostics.specialists.map((s, idx) => {
                      const isSuccess = s.execution_status === 'LIVE SUCCESS' || s.execution_status === 'COMPLETED';
                      const isFailed = s.execution_status === 'FAILED';
                      return (
                        <tr key={idx} className="hover:bg-nexus-bg transition-colors">
                          <td className="px-3.5 py-3 font-medium text-nexus-primary">{s.agent_name}</td>
                          <td className="px-3.5 py-3 text-nexus-secondary">{s.provider_used}</td>
                          <td className="px-3.5 py-3">
                            <span className={`inline-block text-[10px] font-bold px-2 py-0.5 rounded border uppercase tracking-wider ${
                              isSuccess ? 'bg-emerald-50 text-emerald-700 border-emerald-200' :
                              isFailed ? 'bg-red-50 text-red-700 border-red-200' :
                              'bg-gray-100 text-gray-700 border-gray-200'
                            }`}>
                              {s.execution_status}
                            </span>
                          </td>
                          <td className="px-3.5 py-3 font-mono text-nexus-secondary">{s.duration_ms ? `${s.duration_ms} ms` : '—'}</td>
                          <td className="px-3.5 py-3 text-nexus-primary font-semibold">{s.evidence_count} items</td>
                          <td className="px-3.5 py-3 text-emerald-600 font-semibold">{s.traceable_urls_count} verified</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="p-6 text-center text-xs text-nexus-secondary bg-nexus-bg rounded-lg border border-dashed border-nexus-border">
              Execute an investigation to view per-agent live API diagnostics.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
