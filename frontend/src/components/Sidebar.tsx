import type { View } from '../types';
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
export default function Sidebar({ view, setView, demoMode }: {
  view: View; setView: (v: View) => void; demoMode: boolean | null;
}) {
  return (
    <aside className="w-full shrink-0 bg-navy-900 text-white md:min-h-screen md:w-64">
      <div className="p-5">
        <p className="text-xs font-semibold uppercase tracking-widest text-sky-300">Business Analysis</p>
        <h1 className="mt-1 text-xl font-bold leading-tight">AI Business Analyst Assistant</h1>
        {demoMode !== null && (
          <p className="mt-3 inline-block rounded-full bg-amber-400/20 px-3 py-1 text-xs font-semibold text-amber-200">
            {demoMode ? 'Demo mode - no API key' : 'OpenAI connected'}
          </p>
        )}
      </div>
      <nav className="flex flex-wrap gap-1 px-3 pb-5 md:flex-col" aria-label="Main">
        {ITEMS.map((item) => (
          <button key={item.view} onClick={() => setView(item.view)}
            className={`rounded-lg px-3 py-2 text-left text-sm font-medium ${view === item.view ? 'bg-white text-navy-900' : 'text-slate-200 hover:bg-navy-800'}`}>
            {item.label}
          </button>
        ))}
      </nav>
      <p className="hidden px-5 pb-5 text-xs text-slate-400 md:block">
        Local, single-user workspace. Generated content is a draft for stakeholder review - approvals are never assumed.
      </p>
    </aside>
  );
}
