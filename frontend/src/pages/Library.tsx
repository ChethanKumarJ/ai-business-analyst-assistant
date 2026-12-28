import { useEffect, useState } from 'react';
import { api } from '../api';
import DocumentPreview from '../components/DocumentPreview';
import type { BusinessDocument } from '../types';

export default function Library() {
  const [docs, setDocs] = useState<BusinessDocument[]>([]);
  const [selected, setSelected] = useState<BusinessDocument | null>(null);
  const [error, setError] = useState('');
  const refresh = () => api.documents().then(setDocs).catch((e) => setError(e.message));
  useEffect(() => { refresh(); }, []);
  async function remove(doc: BusinessDocument) {
    if (!window.confirm(`Delete "${doc.title}"?`)) return;
    try { await api.deleteDocument(doc.id); if (selected?.id === doc.id) setSelected(null); refresh(); }
    catch (e: any) { setError(e.message); }
  }
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">Documents Library</h2>
        <p className="text-sm text-slate-600">Saved deliverables and project history. Open, edit, export, or delete any document.</p>
      </div>
      {error && <p role="alert" className="card text-red-700">{error}</p>}
      <section className="card overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead><tr className="border-b text-slate-500">
            <th className="py-2 pr-4">Title</th><th className="py-2 pr-4">Type</th>
            <th className="py-2 pr-4">Status</th><th className="py-2 pr-4">Created</th><th className="py-2">Actions</th>
          </tr></thead>
          <tbody>
            {docs.map((d) => (
              <tr key={d.id} className="border-b last:border-0">
                <td className="py-2 pr-4 font-medium">{d.title}{d.demo_mode && <span className="ml-2 text-xs text-amber-700">demo</span>}</td>
                <td className="py-2 pr-4">{d.doc_type.replace(/_/g, ' ')}</td>
                <td className="py-2 pr-4">{d.status.replace(/_/g, ' ')}</td>
                <td className="py-2 pr-4">{d.created_at ? new Date(d.created_at).toLocaleDateString() : ''}</td>
                <td className="py-2">
                  <button className="btn-secondary mr-2" onClick={() => setSelected(d)}>Open</button>
                  <button className="btn-secondary" onClick={() => remove(d)}>Delete</button>
                </td>
              </tr>
            ))}
            {docs.length === 0 && <tr><td colSpan={5} className="py-4 text-slate-500">No documents yet. Generate one from the sidebar.</td></tr>}
          </tbody>
        </table>
      </section>
      {selected && <DocumentPreview doc={selected} onChanged={(d) => { setSelected(d); refresh(); }} />}
    </div>
  );
}
