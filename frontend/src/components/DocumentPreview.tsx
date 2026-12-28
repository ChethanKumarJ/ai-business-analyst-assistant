import { useEffect, useState } from 'react';
import { api } from '../api';
import type { BusinessDocument } from '../types';

export function renderMarkdown(md: string) {
  return md.split('\n').map((line, i) => {
    if (line.startsWith('# ')) return <h2 key={i} className="mt-2 text-2xl font-bold text-navy-900">{line.slice(2)}</h2>;
    if (line.startsWith('## ')) return <h3 key={i} className="mt-5 text-lg font-semibold text-navy-800">{line.slice(3)}</h3>;
    if (line.startsWith('### ')) return <h4 key={i} className="mt-4 font-semibold">{line.slice(4)}</h4>;
    if (line.startsWith('- ')) return <li key={i} className="ml-5 list-disc text-sm">{line.slice(2)}</li>;
    if (!line.trim()) return null;
    return <p key={i} className="mt-2 text-sm leading-6">{line.replace(/\*\*/g, '')}</p>;
  });
}

export default function DocumentPreview({ doc, onChanged, onRegenerate }: {
  doc: BusinessDocument; onChanged?: (d: BusinessDocument) => void; onRegenerate?: () => void;
}) {
  const [editing, setEditing] = useState(false);
  const [markdown, setMarkdown] = useState(doc.content_markdown);
  const [status, setStatus] = useState(doc.status);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  useEffect(() => { setMarkdown(doc.content_markdown); setStatus(doc.status); }, [doc]);

  const mermaid = doc.content?.mermaid_flowchart as string | undefined;
  async function save() {
    setError(''); setMessage('');
    try {
      const updated = await api.updateDocument(doc.id, { content_markdown: markdown, status });
      setEditing(false); setMessage('Saved.'); onChanged?.(updated);
    } catch (e: any) { setError(e.message); }
  }
  return (
    <section className="card" aria-label="Document preview">
      <div className="flex flex-wrap items-center gap-2">
        <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold uppercase">{doc.doc_type.replace(/_/g, ' ')}</span>
        {doc.demo_mode && <span className="rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-800">Demo mode output</span>}
        <select aria-label="Review status" className="input ml-auto w-auto" value={status}
          onChange={(e) => setStatus(e.target.value)}>
          <option value="draft">Draft</option>
          <option value="pending_review">Pending review</option>
          <option value="approved">Approved</option>
        </select>
      </div>
      {mermaid && (
        <div className="mt-4 rounded-lg bg-slate-50 p-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold">Process flowchart (Mermaid)</h3>
            <button className="btn-secondary" onClick={() => navigator.clipboard?.writeText(mermaid)}>Copy Mermaid</button>
          </div>
          <ol className="mt-3 space-y-1">
            {(doc.content.to_be_process || []).map((step: string, i: number) => (
              <li key={i} className="flex items-center gap-2 text-sm">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-navy-800 text-xs font-bold text-white">{i + 1}</span>
                {step}{i < (doc.content.to_be_process.length - 1) && <span aria-hidden="true" className="text-slate-400">-&gt;</span>}
              </li>
            ))}
          </ol>
          <pre className="mt-3 overflow-x-auto rounded bg-navy-900 p-3 text-xs text-slate-100">{mermaid}</pre>
        </div>
      )}
      {editing ? (
        <textarea aria-label="Edit document markdown" className="input mt-4 h-96 font-mono text-xs"
          value={markdown} onChange={(e) => setMarkdown(e.target.value)} />
      ) : (
        <div className="mt-2">{renderMarkdown(markdown)}</div>
      )}
      {message && <p className="mt-3 text-sm font-medium text-emerald-700">{message}</p>}
      {error && <p role="alert" className="mt-3 text-sm font-medium text-red-700">{error}</p>}
      <div className="mt-5 flex flex-wrap gap-2">
        {editing
          ? <button className="btn-primary" onClick={save}>Save changes</button>
          : <button className="btn-secondary" onClick={() => setEditing(true)}>Edit document</button>}
        {!editing && <button className="btn-secondary" onClick={save}>Save status</button>}
        {onRegenerate && <button className="btn-secondary" onClick={onRegenerate}>Regenerate</button>}
        {['docx', 'pdf', 'markdown', 'json'].map((f) => (
          <a key={f} className="btn-secondary" href={api.exportUrl(doc.id, f)} download>
            Download {f.toUpperCase()}
          </a>
        ))}
      </div>
    </section>
  );
}
