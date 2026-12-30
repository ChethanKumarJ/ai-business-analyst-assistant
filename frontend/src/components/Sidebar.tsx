import { useState } from 'react';
import type { View } from '../types';

const ICONS: Record<View, string> = {
  dashboard: 'M4 4h7v7H4zM13 4h7v4h-7zM13 10h7v10h-7zM4 13h7v7H4z',
  brd: 'M6 3h9l4 4v14H6zM9 9h6M9 13h6M9 17h4',
  stories: 'M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2zM4 19a2 2 0 012-2h13',
  functional: 'M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01',
  criteria: 'M5 12l4 4L19 6',
  process: 'M5 4h6v5H5zM13 15h6v5h-6zM8 9v4a2 2 0 002 2h6',
  qa: 'M12 3a7 7 0 00-4 12.7V19a1 1 0 001 1h6a1 1 0 001-1v-3.3A7 7 0 0012 3z',
  library: 'M4 19V5a2 2 0 012-2h13v16H6a2 2 0 00-2 2zm0 0a2 2 0 002 2h13',
};
const ITEMS: { view: View; label: string }[] = [
  { view: 'dashboard', label: 'Dashboard' },
  { view: 'brd', label: 'BRD Generator' },
  { view: 'stories', label: 'User Stories' },
  { view: 'functional', label: 'Functional Requirements' },
  { view: 'criteria', label: 'Acceptance Criteria' },
  { view: 'process', label: 'Process Docs' },
  { view: 'qa', label: 'Document Q&A' },
  { view: 'library', label: 'Documents Library' },
];

export function HealthIndicator({ demoMode }: { demoMode: boolean | null }) {
  if (demoMode === null) {
    return (
      <p className="flex items-center gap-2 text-xs text-red-300">
        <span aria-hidden="true" className="h-2.5 w-2.5 rounded-full bg-red-400" />
        Backend unreachable on port 8000
      </p>
    );
  }
  return (
    <p className="flex items-center gap-2 text-xs text-slate-300">
      <span aria-hidden="true" className="h-2.5 w-2.5 rounded-full bg-emerald-400" />
      Backend connected - {demoMode ? 'demo mode, no API key' : 'OpenAI connected'}
    </p>
  );
}

export default function Sidebar({ view, setView, demoMode }: {
  view: View; setView: (v: View) => void; demoMode: boolean | null;
}) {
  const [open, setOpen] = useState(false);
  const choose = (v: View) => { setView(v); setOpen(false); };
  return (
    <aside className="w-full shrink-0 bg-navy-900 text-white md:sticky md:top-0 md:flex md:h-screen md:w-64 md:flex-col">
      <div className="flex items-center gap-3 p-5">
        <span aria-hidden="true" className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-sky-500 font-black text-navy-900">BA</span>
        <div className="min-w-0">
          <p className="text-[11px] font-semibold uppercase tracking-widest text-sky-300">Business Analysis</p>
          <h1 className="text-lg font-bold leading-tight">AI Business Analyst Assistant</h1>
        </div>
        <button className="btn-secondary ml-auto md:hidden" aria-expanded={open}
          aria-label="Toggle navigation menu" onClick={() => setOpen(!open)}>
          {open ? 'Close' : 'Menu'}
        </button>
      </div>
      <nav className={`${open ? 'flex' : 'hidden'} flex-col gap-1 px-3 pb-4 md:flex`} aria-label="Main">
        {ITEMS.map((item) => (
          <button key={item.view} onClick={() => choose(item.view)} aria-current={view === item.view ? 'page' : undefined}
            className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-left text-sm font-medium transition focus:outline-none focus:ring-2 focus:ring-sky-300 ${view === item.view ? 'bg-white text-navy-900 shadow' : 'text-slate-200 hover:bg-navy-800'}`}>
            <svg aria-hidden="true" viewBox="0 0 24 24" className="h-5 w-5 shrink-0" fill="none"
              stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
              <path d={ICONS[item.view]} />
            </svg>
            {item.label}
          </button>
        ))}
      </nav>
      <div className="mt-auto hidden space-y-3 px-5 pb-5 md:block">
        <HealthIndicator demoMode={demoMode} />
        <p className="text-xs leading-5 text-slate-400">
          Local, single-user workspace. Generated content is a draft for stakeholder review - approvals are never assumed.
        </p>
      </div>
    </aside>
  );
}
