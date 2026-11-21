import React, { useEffect, useState } from 'react';
import { Activity, ShieldCheck, Database, Cpu } from 'lucide-react';
import api from '../services/api';

export default function TopNav() {
  const [health, setHealth] = useState({
    status: 'connecting',
    environment: 'development',
    llm_provider: 'mock',
    database_configured: false,
    database_connected: false,
  });

  useEffect(() => {
    api.get('/health')
      .then((res) => setHealth(res.data))
      .catch(() => {
        setHealth((prev) => ({ ...prev, status: 'offline', database_connected: false }));
      });
  }, []);

  return (
    <header className="h-16 bg-nexus-card border-b border-nexus-border px-8 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <h2 className="text-sm font-semibold text-nexus-primary tracking-wide uppercase">
          Multi-Agent Decision Support System
        </h2>
        <span className="text-xs px-2 py-0.5 rounded bg-[#F0EFEA] text-nexus-secondary border border-nexus-border">
          Phase 2 Persistence
        </span>
      </div>

      <div className="flex items-center gap-6 text-xs text-nexus-secondary">
        <div className="flex items-center gap-1.5">
          <Database size={14} className={health.database_connected ? "text-emerald-500" : "text-amber-500"} />
          <span>PostgreSQL:</span>
          <span className={`font-medium ${health.database_connected ? "text-emerald-600" : "text-amber-600"}`}>
            {health.database_connected ? "Connected" : health.database_configured ? "Unreachable" : "Not Configured"}
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          <Cpu size={14} className="text-nexus-accent" />
          <span>LLM:</span>
          <span className="font-medium text-nexus-primary uppercase">{health.llm_provider}</span>
        </div>

        <div className="flex items-center gap-1.5">
          <span className={`w-2 h-2 rounded-full ${health.status === 'healthy' ? 'bg-emerald-500' : 'bg-amber-500'}`} />
          <span className="capitalize">{health.status}</span>
        </div>
      </div>
    </header>
  );
}
