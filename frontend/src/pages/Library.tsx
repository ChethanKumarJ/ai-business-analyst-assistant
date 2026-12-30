import { useEffect, useMemo, useState } from 'react';
import { api } from '../api';
import DocumentPreview from '../components/DocumentPreview';
import { StatusPill, TypeBadge } from '../components/badges';
import { useToast } from '../components/Toast';
import type { BusinessDocument } from '../types';

export default function Library() {
  const toast = useToast();
  const [docs, setDocs] = useState<BusinessDocument[]>([]);
  const [selected, setSelected] = useState<BusinessDocument | null>(null);
  const [error, setError] = useState('');
  const [query, setQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const refresh = () => api.documents().then(setDocs).catch((e) => setError(e.message));
  useEffect(() => { refresh(); }, []);

  const types = useMemo(() => [...new Set(docs.map((d) => d.doc_type))].sort(), [docs]);
  const visible = docs.filter((d) =>
    (typeFilter === 'all' || d.doc_type === typeFilter) &&
    (statusFilter === 'all' || d.status === statusFilter) &&
    d.title.toLowerCase().includes(query.trim().toLowerCase()));

  async function remove(doc: BusinessDocument) {
    if (!window.confirm(`Delete "${doc.title}"? This cannot be undone.`)) return;
    try {
      await api.deleteDocument(doc.id);
      if (selected?.id === doc.id) setSelected(null);
      toast('success', 'Document deleted.');
      refresh();
    } catch (e: any) { setError(e.message); toast('error', `Delete failed: ${e.message}`); }
  }
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">Documents Library</h2>
        <p className="text-sm text-slate-600">Saved deliverables and project history. Open, edit, export, or delete any document.</p>
      </div>
      {error && <p role="alert" className="card text-red-700">{error}</p>}
      <section className="card">
        <div className="flex flex-wrap gap-3">
          <label className="min-w-52 flex-1 text-sm font-semibold">
            Search documents
            <input className="input mt-1" type="search" placeholder="Search by title..."
              value={query} onChange={(e) => setQuery(e.target.value)} />
          </label>
          <label className="text-sm font-semibold">
            Type
            <select aria-label="Filter by type" className="input mt-1 w-auto" value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}>
              <option value="all">All types</option>
              {types.map((t) => <option key={t} value={t}>{t.replace(/_/g, ' ')}</option>)}
            </select>
          </label>
          <label className="text-sm font-semibold">
            Status
            <select aria-label="Filter by status" className="input mt-1 w-auto" value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="all">All statuses</option>
              <option value="draft">Draft</option>
              <option value="pending_review">Pending review</option>
              <option value="approved">Approved</option>
            </select>
          </label>
        </div>
        <p className="mt-3 text-xs text-slate-500">{visible.length} of {docs.length} documents</p>
        {visible.length === 0 ? (
          <div className="py-10 text-center">
            <p className="font-semibold text-navy-800">No documents match</p>
            <p className="mt-1 text-sm text-slate-500">
              {docs.length === 0
                ? 'Generate your first deliverable from the sidebar, for example a BRD.'
                : 'Try a different search or clear the filters.'}
            </p>
          </div>
        ) : (
          <ul className="mt-4 grid gap-4 md:grid-cols-2">
            {visible.map((d) => (
              <li key={d.id} className="rounded-xl border border-slate-200 p-4 transition hover:border-navy-700 hover:shadow">
                <div className="flex flex-wrap items-center gap-2">
                  <TypeBadge docType={d.doc_type} />
                  <StatusPill status={d.status} />
                  {d.demo_mode && <span className="text-xs font-semibold text-amber-700">demo</span>}
                  <span className="ml-auto text-xs text-slate-400">
                    {d.created_at ? new Date(d.created_at).toLocaleDateString() : ''}
                  </span>
                </div>
                <p className="mt-2 font-semibold leading-snug text-navy-900">{d.title}</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  <button className="btn-primary px-3 py-1.5" onClick={() => setSelected(d)}>Open</button>
                  {['pdf', 'docx'].map((f) => (
                    <a key={f} className="btn-secondary" href={api.exportUrl(d.id, f)} download
                      aria-label={`Download ${d.title} as ${f.toUpperCase()}`}
                      onClick={() => toast('success', `Downloading ${f.toUpperCase()} export.`)}>
                      {f.toUpperCase()}
                    </a>
                  ))}
                  <button className="btn-secondary ml-auto text-red-700" onClick={() => remove(d)}
                    aria-label={`Delete ${d.title}`}>Delete</button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>
      {selected && <DocumentPreview doc={selected} onChanged={(d) => { setSelected(d); refresh(); }} />}
    </div>
  );
}
