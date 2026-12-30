import { useEffect, useState } from 'react';
import { api } from './api';
import Sidebar from './components/Sidebar';
import { ToastProvider } from './components/Toast';
import Dashboard from './pages/Dashboard';
import DocumentQA from './pages/DocumentQA';
import GeneratorPage from './pages/GeneratorPage';
import Library from './pages/Library';
import type { View } from './types';

export default function App() {
  const [view, setView] = useState<View>('dashboard');
  const [demoMode, setDemoMode] = useState<boolean | null>(null);
  useEffect(() => { api.health().then((h) => setDemoMode(h.demo_mode)).catch(() => setDemoMode(null)); }, []);
  return (
    <ToastProvider>
    <div className="flex min-h-screen flex-col md:flex-row">
      <Sidebar view={view} setView={setView} demoMode={demoMode} />
      <main className="mx-auto w-full max-w-6xl flex-1 p-4 md:p-8">
        {demoMode && (
          <p className="mb-5 rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900">
            Demo mode is active: outputs are generated deterministically from your input on the backend.
            Set OPENAI_API_KEY on the backend to use the OpenAI API. The key is never exposed to the frontend.
          </p>
        )}
        {view === 'dashboard' && <Dashboard setView={setView} />}
        {['brd', 'stories', 'functional', 'criteria', 'process'].includes(view) && <GeneratorPage key={view} kind={view} />}
        {view === 'qa' && <DocumentQA />}
        {view === 'library' && <Library />}
      </main>
    </div>
    </ToastProvider>
  );
}
