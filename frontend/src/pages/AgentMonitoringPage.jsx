import React, { useEffect, useState } from 'react';
import { Cpu, CheckCircle2, Clock, ExternalLink } from 'lucide-react';
import api from '../services/api';

export default function AgentMonitoringPage() {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/agents')
      .then((res) => setAgents(res.data))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-nexus-primary tracking-tight">Specialist Agents Monitoring</h1>
        <p className="text-sm text-nexus-secondary mt-1">
          Roster of the four independent AI agents, core inquiry focus, ownership, and phase status.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(Array.isArray(agents) ? agents : []).map((agent) => (
          <div key={agent.agent_id} className="bg-nexus-card border border-nexus-border rounded p-5 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-nexus-bg border border-nexus-border text-nexus-primary font-semibold">
                  {agent.agent_id}
                </span>
                <span className={`text-[10px] font-semibold px-2 py-0.5 rounded ${
                  agent.status === 'FOUNDATION_READY' 
                    ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' 
                    : agent.status === 'EXTERNAL_DEVELOPMENT'
                    ? 'bg-blue-50 text-blue-700 border border-blue-200'
                    : 'bg-gray-100 text-gray-700'
                }`}>
                  {agent.status}
                </span>
              </div>

              <h2 className="text-base font-bold text-nexus-primary">{agent.name}</h2>
              <p className="text-xs text-nexus-secondary font-medium mt-1">Owner: {agent.owner}</p>

              <div className="mt-4 p-3 bg-nexus-bg rounded border border-nexus-border">
                <span className="text-[10px] uppercase font-bold text-nexus-secondary tracking-wider block">
                  Core Question
                </span>
                <p className="text-xs font-semibold text-nexus-primary italic mt-0.5">
                  "{agent.core_question}"
                </p>
              </div>
            </div>

            <div className="mt-5 pt-3 border-t border-nexus-border flex items-center justify-between text-xs">
              <span className="text-nexus-secondary">Deliverable:</span>
              <span className="font-semibold text-nexus-primary">{agent.deliverable}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
