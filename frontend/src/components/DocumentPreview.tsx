import { useEffect, useState } from 'react';
import { api } from '../api';
import type { BusinessDocument } from '../types';
import Flowchart from './Flowchart';
import { PriorityBadge, StatusPill, TypeBadge } from './badges';
import { useToast } from './Toast';

function inline(text: string) {
  return text.split('**').map((part, i) =>
    i % 2 === 1 ? <strong key={i} className="font-semibold text-navy-900">{part}</strong> : part);
}

export function renderMarkdown(md: string) {
  return md.split('\n').map((line, i) => {
    if (line.startsWith('# ')) return <h2 key={i} className="mt-2 text-2xl font-bold text-navy-900">{line.slice(2)}</h2>;
    if (line.startsWith('## ')) return <h3 key={i} className="mt-5 text-lg font-semibold text-navy-800">{line.slice(3)}</h3>;
    if (line.startsWith('### ')) return <h4 key={i} className="mt-4 font-semibold">{line.slice(4)}</h4>;
    if (line.startsWith('#### ')) return <h5 key={i} className="mt-3 text-sm font-semibold uppercase tracking-wide text-slate-500">{line.slice(5)}</h5>;
    if (line.startsWith('- ')) return <li key={i} className="ml-5 list-disc text-sm leading-6">{inline(line.slice(2))}</li>;
    if (!line.trim() || line.startsWith('```')) return null;
    return <p key={i} className="mt-2 text-sm leading-6">{inline(line)}</p>;
  });
}

/** Split markdown into a title plus one card per ## section. */
export function splitSections(md: string): { title: string; sections: { heading: string; body: string }[] } {
  const lines = md.split('\n');
  let title = '';
  const sections: { heading: string; body: string[] }[] = [];
  let current: { heading: string; body: string[] } | null = null;
  for (const line of lines) {
    if (line.startsWith('# ') && !title) { title = line.slice(2); continue; }
    if (line.startsWith('## ')) {
      current = { heading: line.slice(3), body: [] };
      sections.push(current);
      continue;
    }
    if (current) current.body.push(line);
    else if (line.trim()) {
      current = { heading: 'Overview', body: [line] };
      sections.push(current);
    }
  }
  return { title, sections: sections.map((s) => ({ heading: s.heading, body: s.body.join('\n') })) };
}

export default function DocumentPreview({ doc, onChanged, onRegenerate }: {
  doc: BusinessDocument; onChanged?: (d: BusinessDocument) => void; onRegenerate?: () => void;
}) {
  const toast = useToast();
  const [editing, setEditing] = useState(false);
  const [markdown, setMarkdown] = useState(doc.content_markdown);
  const [status, setStatus] = useState(doc.status);
  const [error, setError] = useState('');
  useEffect(() => { setMarkdown(doc.content_markdown); setStatus(doc.status); }, [doc]);

  const mermaid = doc.content?.mermaid_flowchart as string | undefined;
  const steps = (doc.content?.to_be_process || []) as string[];
  const requirements = (doc.content?.functional_requirements || doc.content?.requirements || []) as any[];
  const { title, sections } = splitSections(markdown);

  async function save() {
    setError('');
    try {
      const updated = await api.updateDocument(doc.id, { content_markdown: markdown, status });
      setEditing(false); toast('success', 'Document saved.'); onChanged?.(updated);
    } catch (e: any) { setError(e.message); toast('error', `Save failed: ${e.message}`); }
  }
  return (
    <section className="space-y-4" aria-label="Document preview">
      <div className="card">
        <div className="flex flex-wrap items-center gap-2">
          <TypeBadge docType={doc.doc_type} />
          <StatusPill status={status} />
          {doc.demo_mode && <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-semibold text-amber-800">Demo mode output</span>}
          {doc.created_at && <span className="text-xs text-slate-400">{new Date(doc.created_at).toLocaleDateString()}</span>}
          <label className="ml-auto flex items-center gap-2 text-xs font-semibold text-slate-500">
            Review status
            <select aria-label="Review status" className="input w-auto" value={status}
              onChange={(e) => setStatus(e.target.value)}>
              <option value="draft">Draft</option>
              <option value="pending_review">Pending review</option>
              <option value="approved">Approved</option>
            </select>
          </label>
        </div>
        {title && <h2 className="mt-3 text-2xl font-bold text-navy-900">{title}</h2>}
        {requirements.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2" aria-label="Requirement priorities">
            {requirements.map((r) => (
              <span key={r.id} className="flex items-center gap-1.5 rounded-full bg-slate-100 py-0.5 pl-2.5 pr-1 text-xs font-semibold">
                {r.id}<PriorityBadge priority={String(r.priority || 'Medium')} />
              </span>
            ))}
          </div>
        )}
        <div className="mt-4 flex flex-wrap gap-2">
          {editing
            ? <button className="btn-primary" onClick={save}>Save changes</button>
            : <button className="btn-secondary" onClick={() => setEditing(true)}>Edit document</button>}
          {!editing && <button className="btn-secondary" onClick={save}>Save status</button>}
          {onRegenerate && <button className="btn-secondary" onClick={onRegenerate}>Regenerate</button>}
          {['docx', 'pdf', 'markdown', 'json'].map((f) => (
            <a key={f} className="btn-secondary" href={api.exportUrl(doc.id, f)} download
              onClick={() => toast('success', `Downloading ${f.toUpperCase()} export.`)}>
              Download {f.toUpperCase()}
            </a>
          ))}
        </div>
        {error && <p role="alert" className="mt-3 text-sm font-medium text-red-700">{error}</p>}
      </div>

      {mermaid && (
        <div className="card">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-semibold text-navy-800">Process flowchart</h3>
            <button className="btn-secondary"
              onClick={() => { navigator.clipboard?.writeText(mermaid); toast('success', 'Mermaid definition copied.'); }}>
              Copy Mermaid
            </button>
          </div>
          <div className="mt-4 overflow-x-auto rounded-lg bg-slate-50 p-4">
            <Flowchart steps={steps} />
          </div>
          <details className="mt-3">
            <summary className="cursor-pointer text-sm font-medium text-slate-600">Mermaid definition</summary>
            <pre className="mt-2 overflow-x-auto rounded bg-navy-900 p-3 text-xs text-slate-100">{mermaid}</pre>
          </details>
        </div>
      )}

      {editing ? (
        <div className="card">
          <label className="text-sm font-semibold" htmlFor="doc-markdown">Edit document markdown</label>
          <textarea id="doc-markdown" aria-label="Edit document markdown" className="input mt-2 h-96 font-mono text-xs"
            value={markdown} onChange={(e) => setMarkdown(e.target.value)} />
        </div>
      ) : (
        sections.map((section) => (
          <article key={section.heading} className="card">
            <h3 className="border-b border-slate-100 pb-2 text-lg font-semibold text-navy-800">{section.heading}</h3>
            <div>{renderMarkdown(section.body)}</div>
          </article>
        ))
      )}
    </section>
  );
}
