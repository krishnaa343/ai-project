import React, { useEffect, useState } from 'react';
import { Settings as SettingsIcon, Shield, Database, Cpu, Lock } from 'lucide-react';
import api from '../services/api';

export default function SettingsPage() {
  const [health, setHealth] = useState({
    database_configured: false,
    database_connected: false,
    database_details: 'Checking...',
    llm_provider: 'mock'
  });

  useEffect(() => {
    api.get('/health')
      .then((res) => setHealth(res.data))
      .catch((err) => console.error(err));
  }, []);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">System Configuration & Safeguards</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Centralized environment, LLM cost management limits, and PostgreSQL database status.
        </p>
      </div>

      <div className="space-y-4">
        {/* Cost Controls */}
        <div className="bg-nexus-card border border-nexus-border rounded p-6">
          <div className="flex items-center gap-3 mb-4">
            <Shield size={18} className="text-nexus-accent" />
            <h2 className="text-sm font-semibold uppercase tracking-wider text-nexus-primary">
              API Cost & Safeguard Limits
            </h2>
          </div>
          <div className="grid grid-cols-2 gap-4 text-xs">
            <div className="p-3 bg-nexus-bg rounded border border-nexus-border">
              <span className="text-nexus-secondary block">Max LLM Calls Per Investigation</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">50 calls</span>
            </div>
            <div className="p-3 bg-nexus-bg rounded border border-nexus-border">
              <span className="text-nexus-secondary block">Max Tokens Per Investigation</span>
              <span className="text-sm font-bold text-nexus-primary mt-1 block">200,000 tokens</span>
            </div>
          </div>
        </div>

        {/* Integration Status */}
        <div className="bg-nexus-card border border-nexus-border rounded p-6">
          <div className="flex items-center gap-3 mb-4">
            <Database size={18} className="text-nexus-accent" />
            <h2 className="text-sm font-semibold uppercase tracking-wider text-nexus-primary">
              Backend Services Status
            </h2>
          </div>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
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
            <div className="flex justify-between items-center py-2 border-b border-nexus-border">
              <span className="text-nexus-secondary">Qdrant Vector Database</span>
              <span className="px-2 py-0.5 rounded bg-gray-100 text-gray-700 font-medium">Optional / Phase 3 Integration</span>
            </div>
            <div className="flex justify-between items-center py-2">
              <span className="text-nexus-secondary">LLM Provider Mode</span>
              <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-medium border border-emerald-200">
                Deterministic Mock (Zero Cost Guaranteed)
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
