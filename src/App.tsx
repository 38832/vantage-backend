/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState } from 'react';
import { Server, Database, ExternalLink, LayoutDashboard } from 'lucide-react';
import { DatabaseSchemaView } from './DatabaseSchemaView';
import { AdminDashboardView } from './AdminDashboardView';

type ActiveTab = 'admin' | 'database';

const BACKEND_ORIGIN = (
  import.meta.env.VITE_API_URL || 'http://localhost:8000'
).replace(/\/api\/?$/, '');

export default function App() {
  const [activeTab, setActiveTab] = useState<ActiveTab>('admin');
  const [copiedSnippet, setCopiedSnippet] = useState(false);

  React.useEffect(() => {
    const parseHash = () => {
      const hash = window.location.hash.replace('#', '');
      if (hash === 'admin' || hash === 'database') {
        setActiveTab(hash);
      }
    };
    parseHash();
    window.addEventListener('hashchange', parseHash);
    return () => window.removeEventListener('hashchange', parseHash);
  }, []);

  const switchTab = (tab: ActiveTab) => {
    setActiveTab(tab);
    window.location.hash = tab;
  };

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedSnippet(true);
    setTimeout(() => setCopiedSnippet(false), 2000);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-amber-500 selection:text-slate-950">
      <header className="sticky top-0 z-40 bg-slate-900/90 backdrop-blur-md border-b border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-18 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-amber-500 to-yellow-400 flex items-center justify-center font-black text-slate-950 shadow-lg shadow-amber-500/20">
              <Server className="w-5 h-5 text-slate-950" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-extrabold text-2xl text-white tracking-tight">
                  UGET<span className="text-amber-400">JOB</span>
                </span>
                <span className="text-[11px] font-mono bg-blue-500/15 text-cyan-400 px-2 py-0.5 rounded-full border border-blue-500/30">
                  Recruiter Command Center
                </span>
              </div>
              <p className="text-[11px] text-slate-400 font-medium hidden sm:block">
                Nouman&apos;s Manpower Consultancy • ATS &amp; Backend Operations
              </p>
            </div>
          </div>

          <nav className="flex items-center space-x-1 bg-slate-800/80 p-1 rounded-xl border border-slate-700/60 text-xs font-semibold">
            <button
              type="button"
              onClick={() => switchTab('admin')}
              className={`flex items-center space-x-1.5 px-3.5 py-2 rounded-lg transition ${
                activeTab === 'admin' ? 'bg-amber-500 text-slate-950 font-bold' : 'text-slate-300 hover:text-white'
              }`}
            >
              <LayoutDashboard className="w-4 h-4" />
              <span>Applications &amp; ATS</span>
            </button>
            <button
              type="button"
              onClick={() => switchTab('database')}
              className={`flex items-center space-x-1.5 px-3.5 py-2 rounded-lg transition ${
                activeTab === 'database' ? 'bg-amber-500 text-slate-950 font-bold' : 'text-slate-300 hover:text-white'
              }`}
            >
              <Database className="w-4 h-4" />
              <span>SQL &amp; Storage</span>
            </button>
            <a
              href={`${BACKEND_ORIGIN}/docs`}
              target="_blank"
              rel="noreferrer"
              className="flex items-center space-x-1.5 px-3.5 py-2 rounded-lg text-cyan-300 hover:text-white transition"
            >
              <span>API Docs</span>
              <ExternalLink className="w-3.5 h-3.5" />
            </a>
          </nav>

          <div className="hidden lg:flex items-center space-x-2 text-xs">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
            <span className="text-slate-300 font-medium">Backend Ready</span>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 flex-1 w-full space-y-8">
        {activeTab === 'admin' && (
          <AdminDashboardView onCopy={handleCopy} copiedSnippet={copiedSnippet} />
        )}
        {activeTab === 'database' && (
          <DatabaseSchemaView onCopy={handleCopy} copiedSnippet={copiedSnippet} />
        )}
      </main>

      <footer className="bg-slate-900 border-t border-slate-800 py-6 text-center text-xs text-slate-500">
        © {new Date().getFullYear()} UGETJOB — Nouman&apos;s Manpower Consultancy. FastAPI + SQLAlchemy + Supabase Backend API.
      </footer>
    </div>
  );
}
