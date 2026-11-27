import React from 'react';
import { Link } from 'react-router-dom';
import { Activity, ShieldCheck, HelpCircle } from 'lucide-react';

export default function TopNav() {
  return (
    <header className="h-16 bg-nexus-card border-b border-nexus-border px-8 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <h2 className="text-xs font-bold text-nexus-primary tracking-wider uppercase">
          Strategic Decision Support Platform
        </h2>
      </div>

      <div className="flex items-center gap-5 text-xs text-nexus-secondary">
        <div className="flex items-center gap-1.5 text-emerald-600 font-medium">
          <span className="w-2 h-2 rounded-full bg-emerald-500" />
          <span>All Systems Operational</span>
        </div>

        <Link
          to="/settings"
          className="text-nexus-secondary hover:text-nexus-primary transition-colors text-xs font-medium"
        >
          System Diagnostics
        </Link>
      </div>
    </header>
  );
}
