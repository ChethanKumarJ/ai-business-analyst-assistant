import { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../api';
import type { DashboardData, View } from '../types';

const COLORS = ['#122c52', '#2563eb', '#0ea5e9', '#f59e0b', '#10b981', '#8b5cf6'];

export function StatCards({ data }: { data: DashboardData }) {
  const stats = [
    ['Total documents', data.total_documents],
    ['BRDs created', data.brds_created],
    ['User stories', data.user_stories_generated],
    ['Functional requirements', data.functional_requirements_generated],
  ] as const;
  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      {stats.map(([label, value]) => (
        <div key={label} className="card">
          <p className="text-sm font-medium text-slate-500">{label}</p>
          <p className="mt-1 text-3xl font-bold text-navy-900">{value}</p>
        </div>
      ))}
    </div>
  );
}

export default function Dashboard({ setView }: { setView: (v: View) => void }) {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState('');
  useEffect(() => { api.dashboard().then(setData).catch((e) => setError(e.message)); }, []);
  if (error) return <p role="alert" className="card text-red-700">Could not load dashboard: {error}. Is the backend running on port 8000?</p>;
  if (!data) return <p className="card">Loading dashboard...</p>;
  const chart = data.documents_by_type.map((d) => ({ name: d.type.replace(/_/g, ' '), count: d.count }));
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">Business Analysis Dashboard</h2>
        <p className="text-sm text-slate-600">Deliverables generated, projects in flight, and items waiting for review.</p>
      </div>
      <StatCards data={data} />
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card" aria-label="Documents by type chart">
          <h3 className="font-semibold">Documents by type</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chart}>
                <CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} /><Tooltip />
                <Bar dataKey="count" fill="#122c52" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
        <section className="card" aria-label="Share by type chart">
          <h3 className="font-semibold">Share by type</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={chart} dataKey="count" nameKey="name" outerRadius={85} label>
                  {chart.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie><Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card">
          <h3 className="font-semibold">Recent projects</h3>
          <ul className="mt-3 space-y-2">
            {data.recent_projects.map((p) => (
              <li key={p.id} className="flex justify-between text-sm">
                <span>{p.name}{p.is_sample && <span className="ml-2 rounded bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800">Sample</span>}</span>
                <span className="text-slate-400">{p.created_at ? new Date(p.created_at).toLocaleDateString() : ''}</span>
              </li>
            ))}
            {data.recent_projects.length === 0 && <li className="text-sm text-slate-500">No projects yet.</li>}
          </ul>
        </section>
        <section className="card">
          <h3 className="font-semibold">Pending review ({data.pending_review.length})</h3>
          <ul className="mt-3 space-y-2">
            {data.pending_review.slice(0, 6).map((d) => (
              <li key={d.id} className="text-sm">{d.title}
                <span className="ml-2 text-xs uppercase text-slate-400">{d.doc_type.replace(/_/g, ' ')}</span></li>
            ))}
            {data.pending_review.length === 0 && <li className="text-sm text-slate-500">Nothing pending review.</li>}
          </ul>
          <button className="btn-secondary mt-4" onClick={() => setView('library')}>Open documents library</button>
        </section>
      </div>
    </div>
  );
}
