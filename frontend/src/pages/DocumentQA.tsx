import { useEffect, useState } from 'react';
import { api } from '../api';
import type { UploadedDoc } from '../types';

export default function DocumentQA() {
  const [uploads, setUploads] = useState<UploadedDoc[]>([]);
  const [selected, setSelected] = useState<number | null>(null);
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const refresh = () => api.uploads().then((u) => { setUploads(u); if (u[0]) setSelected(u[0].id); }).catch((e) => setError(e.message));
  useEffect(() => { refresh(); }, []);
  async function onFile(file: File | undefined) {
    if (!file) return;
    setBusy(true); setError('');
    try { const up = await api.upload(file); await refresh(); setSelected(up.id); }
    catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }
  async function ask() {
    if (!selected || !question.trim()) return;
    setBusy(true); setError('');
    try { setResult(await api.ask(selected, question)); }
    catch (e: any) { setError(e.message); } finally { setBusy(false); }
  }
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">Document Upload and Analysis</h2>
        <p className="text-sm text-slate-600">Upload a PDF, DOCX, or TXT business document (max 10 MB) and ask source-grounded questions. Answers cite excerpts and flag missing information.</p>
      </div>
      <section className="card space-y-4">
        <label className="block text-sm font-semibold">Upload document
          <input type="file" accept=".pdf,.docx,.txt" className="input mt-1"
            onChange={(e) => onFile(e.target.files?.[0])} /></label>
        {uploads.length > 0 && (
          <label className="block text-sm font-semibold">Ask about
            <select className="input mt-1" value={selected ?? ''} onChange={(e) => setSelected(Number(e.target.value))}>
              {uploads.map((u) => <option key={u.id} value={u.id}>{u.filename} ({u.file_type}, {u.character_count} characters)</option>)}
            </select></label>
        )}
        <label className="block text-sm font-semibold">Question
          <input className="input mt-1" placeholder="What does the document say about approval rules?"
            value={question} onChange={(e) => setQuestion(e.target.value)} /></label>
        <button className="btn-primary" disabled={busy || !selected} onClick={ask}>{busy ? 'Working...' : 'Ask question'}</button>
        {error && <p role="alert" className="text-sm font-medium text-red-700">{error}</p>}
      </section>
      {result && (
        <section className="card" aria-label="Answer">
          {result.demo_mode && <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">Demo mode - extractive retrieval</span>}
          <p className="mt-3 text-sm leading-6">{result.answer}</p>
          {result.excerpts?.length > 0 && (
            <>
              <h3 className="mt-4 font-semibold">Source excerpts</h3>
              {result.excerpts.map((x: string, i: number) => (
                <blockquote key={i} className="mt-2 border-l-4 border-navy-700 bg-slate-50 p-3 text-sm">{x}</blockquote>
              ))}
            </>
          )}
          {result.missing_information?.length > 0 && (
            <>
              <h3 className="mt-4 font-semibold">Missing information</h3>
              <ul>{result.missing_information.map((x: string, i: number) => <li key={i} className="ml-5 list-disc text-sm">{x}</li>)}</ul>
            </>
          )}
        </section>
      )}
    </div>
  );
}
