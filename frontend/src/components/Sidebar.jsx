import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  PlusCircle, 
  Cpu, 
  FileText, 
  Activity
} from 'lucide-react';

const navItems = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Analyse Business', path: '/investigations/new', icon: PlusCircle },
  { name: 'Agents Roster', path: '/agents', icon: Cpu },
  { name: 'Reports', path: '/reports', icon: FileText },
  { name: 'System Status', path: '/settings', icon: Activity },
];

export default function Sidebar() {
  return (
    <aside className="w-64 bg-nexus-sidebar text-white flex flex-col justify-between border-r border-[#1e1e1e] min-h-screen">
      <div>
        {/* Brand Header */}
        <div className="h-16 flex items-center px-6 gap-3 border-b border-[#1e1e1e]">
          <div className="w-8 h-8 rounded-lg bg-nexus-accent flex items-center justify-center text-nexus-sidebar font-bold tracking-wider text-sm shadow-sm">
            NX
          </div>
          <div>
            <h1 className="font-bold text-sm tracking-wide text-white">NEXUS</h1>
            <p className="text-[11px] text-gray-400 font-medium">Business Intelligence</p>
          </div>
        </div>

        {/* Navigation Links */}
        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-xs font-medium transition-colors ${
                    isActive
                      ? 'bg-[#1e1e1e] text-white font-semibold shadow-sm'
                      : 'text-gray-400 hover:text-white hover:bg-[#151515]'
                  }`
                }
              >
                <Icon size={16} className="text-gray-400" />
                {item.name}
              </NavLink>
            );
          })}
        </nav>
      </div>

      {/* Clean Status Footer */}
      <div className="p-4 border-t border-[#1e1e1e] text-xs text-gray-400">
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-medium text-gray-400">Platform Status</span>
          <span className="flex items-center gap-1.5 text-emerald-400 font-semibold text-[11px]">
            <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
            Operational
          </span>
        </div>
        <p className="text-[10px] text-gray-500 mt-1">Enterprise Intelligence Suite</p>
      </div>
    </aside>
  );
}
