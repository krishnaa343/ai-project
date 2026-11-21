import React, { useEffect, useState } from 'react';
import { Settings as SettingsIcon, Shield, Database, Cpu, Search, Globe, HardDrive } from 'lucide-react';
import api from '../services/api';

export default function SettingsPage() {
  const [health, setHealth] = useState({
    database_configured: false,
    database_connected: false,
    database_details: 'Checking...',
    llm_provider: 'mock'
  });

  const [aiStatus, setAiStatus] = useState({
    configured_provider: 'mock',
    active_model: 'gpt-4o-mini',
    is_mock: true,
    openai_configured: false,
    status: 'operational'
  });

  const [researchStatus, setResearchStatus] = useState({
    search_provider: 'mock',
    is_mock: true,
    tavily_configured: false,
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

  useEffect(() => {
    api.get('/health').then((res) => setHealth(res.data)).catch(console.error);
    api.get('/ai/status').then((res) => setAiStatus(res.data)).catch(console.error);
    api.get('/research/status').then((res) => setResearchStatus(res.data)).catch(console.error);
    api.get('/usage/summary').then((res) => setUsageSummary(res.data)).catch(console.error);
  }, []);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">System & AI Infrastructure Settings</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Real-time diagnostics for Centralized LLM, Web Search, Content Extraction, Caching, and Resource Safeguards.
        </p>
      </div>

      <div className="space-y-4">
        {/* Cost & Token Safeguards */}
        <div className="bg-nexus-card border border-nexus-border rounded p-6">
          <div className="flex items-center gap-3 mb-4">
            <Shield size={18} className="text-nexus-accent" />
            <h2 className="text-sm font-semibold uppercase tracking-wider text-nexus-primary">
              Investigation Budget & Cost Safeguards
            </h2>
          </div>
          <div className="grid grid-cols-3 gap-4 text-xs">
            <div className="p-3 bg-nexus-bg rounded border border-nexus-border">
              <span className="text-nexus-secondary block">Max LLM Calls Limit</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">{usageSummary.max_calls_limit} calls / inv</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded border border-nexus-border">
              <span className="text-nexus-secondary block">Max Token Budget</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">{usageSummary.max_tokens_limit.toLocaleString()} tokens</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded border border-nexus-border">
              <span className="text-nexus-secondary block">Session Expenditure</span>
              <span className="text-sm font-bold text-emerald-600 mt-1 block">${usageSummary.total_estimated_cost_usd.toFixed(4)} USD</span>
            </div>
          </div>
        </div>

        {/* Centralized AI Infrastructure */}
        <div className="bg-nexus-card border border-nexus-border rounded p-6">
          <div className="flex items-center gap-3 mb-4">
            <Cpu size={18} className="text-nexus-accent" />
            <h2 className="text-sm font-semibold uppercase tracking-wider text-nexus-primary">
              Centralized LLM Infrastructure
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Active Provider & Model</span>
              <span className="font-semibold text-nexus-primary uppercase">
                {aiStatus.configured_provider} ({aiStatus.active_model})
              </span>
            </div>
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Execution Mode</span>
              <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-medium border border-emerald-200">
                {aiStatus.is_mock ? 'Deterministic Mock (Zero Cost Guaranteed)' : 'Live Vendor API'}
              </span>
            </div>
            <div className="flex justify-between items-center py-2">
              <span className="text-nexus-secondary">OpenAI Provider Integration</span>
              <span className={`px-2 py-0.5 rounded font-medium ${
                aiStatus.openai_configured ? 'bg-emerald-50 text-emerald-700' : 'bg-gray-100 text-gray-600'
              }`}>
                {aiStatus.openai_configured ? 'Configured in Environment' : 'Optional / Not Configured'}
              </span>
            </div>
          </div>
        </div>

        {/* Web Search & Extraction Infrastructure */}
        <div className="bg-nexus-card border border-nexus-border rounded p-6">
          <div className="flex items-center gap-3 mb-4">
            <Search size={18} className="text-nexus-accent" />
            <h2 className="text-sm font-semibold uppercase tracking-wider text-nexus-primary">
              Web Search & Content Extraction
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Search Engine Provider</span>
              <span className="font-semibold text-nexus-primary uppercase">{researchStatus.search_provider}</span>
            </div>
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">SSRF & Safe Extraction Engine</span>
              <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-medium border border-emerald-200">
                Active (Private IP / DNS Pinning Protection)
              </span>
            </div>
            <div className="flex justify-between items-center py-2">
              <span className="text-nexus-secondary">Tavily Search API</span>
              <span className={`px-2 py-0.5 rounded font-medium ${
                researchStatus.tavily_configured ? 'bg-emerald-50 text-emerald-700' : 'bg-gray-100 text-gray-600'
              }`}>
                {researchStatus.tavily_configured ? 'Configured in Environment' : 'Optional / Not Configured'}
              </span>
            </div>
          </div>
        </div>

        {/* Research Cache & Persistence */}
        <div className="bg-nexus-card border border-nexus-border rounded p-6">
          <div className="flex items-center gap-3 mb-4">
            <HardDrive size={18} className="text-nexus-accent" />
            <h2 className="text-sm font-semibold uppercase tracking-wider text-nexus-primary">
              Research Caching & Persistence
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">In-Memory LRU Cache</span>
              <span className="text-nexus-primary font-medium">
                {researchStatus.cache_stats.entries_count} entries cached (Hits: {researchStatus.cache_stats.hits}, Misses: {researchStatus.cache_stats.misses})
              </span>
            </div>
            <div className="flex justify-between items-center py-2">
              <div>
                <span className="text-nexus-primary font-medium block">PostgreSQL Persistence</span>
                <span className="text-nexus-secondary text-[11px] block">{health.database_details}</span>
              </div>
              <span className={`px-2 py-0.5 rounded font-medium ${
                health.database_connected
                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                  : 'bg-amber-50 text-amber-700 border border-amber-200'
              }`}>
                {health.database_connected ? 'Connected' : 'Unreachable / Check Service'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
