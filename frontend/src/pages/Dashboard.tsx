import { useEffect, useState } from 'react';
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, LabelList, Legend, Line, LineChart,
  Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import { api } from '../api';
import { StatusPill } from '../components/badges';
import type { DashboardData, View } from '../types';

const COLORS = ['#122c52', '#2563eb', '#0ea5e9', '#f59e0b', '#10b981', '#8b5cf6'];
const STATUS_COLORS: Record<string, string> = {
  approved: '#10b981', pending_review: '#f59e0b', draft: '#94a3b8',
};
const pretty = (s: string) => s.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());

export function StatCards({ data }: { data: DashboardData }) {
  const activity = (data.generation_activity || []).map((d) => ({ count: d.count }));
  const stats = [
    ['Total documents', data.total_documents],
    ['BRDs created', data.brds_created],
    ['User stories', data.user_stories_generated],
    ['Functional requirements', data.functional_requirements_generated],
  ] as const;
  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      {stats.map(([label, value], i) => (
        <div key={label} className="card">
          <p className="text-sm font-medium text-slate-500">{label}</p>
          <div className="mt-1 flex items-end justify-between gap-2">
            <p className="text-3xl font-bold text-navy-900">{value}</p>
            {activity.length > 1 && (
              <div className="h-9 w-24" aria-hidden="true">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={activity}>
                    <Line type="monotone" dataKey="count" stroke={COLORS[i % COLORS.length]}
                      strokeWidth={2} dot={false} isAnimationActive={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
          <p className="mt-1 text-xs text-slate-400">Generation trend, last 14 days</p>
        </div>
      ))}
    </div>
  );
}

function EmptyChart({ message }: { message: string }) {
  return <p className="flex h-64 items-center justify-center text-sm text-slate-500">{message}</p>;
}

export function DashboardSkeleton() {
  return (
    <div className="space-y-6" aria-label="Loading dashboard" aria-busy="true">
      <div className="h-8 w-72 animate-pulse rounded bg-slate-200" />
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[1, 2, 3, 4].map((i) => <div key={i} className="card h-28 animate-pulse bg-slate-100" />)}
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card h-80 animate-pulse bg-slate-100" />
        <div className="card h-80 animate-pulse bg-slate-100" />
      </div>
    </div>
  );
}

export default function Dashboard({ setView }: { setView: (v: View) => void }) {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState('');
  useEffect(() => { api.dashboard().then(setData).catch((e) => setError(e.message)); }, []);
  if (error) return <p role="alert" className="card text-red-700">Could not load dashboard: {error}. Is the backend running on port 8000?</p>;
  if (!data) return <DashboardSkeleton />;
  const byType = data.documents_by_type.map((d) => ({ name: pretty(d.type), count: d.count }));
  const byStatus = (data.documents_by_status || []).map((d) => ({
    name: pretty(d.status), status: d.status, count: d.count,
  }));
  const activity = data.generation_activity || [];
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">Business Analysis Dashboard</h2>
        <p className="text-sm text-slate-600">Deliverables generated, projects in flight, and items waiting for review.</p>
      </div>
      <StatCards data={data} />
      <section className="card" aria-label="Generation activity chart">
        <h3 className="font-semibold">Generation activity, last 14 days</h3>
        {activity.some((d) => d.count > 0) ? (
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={activity}>
                <defs>
                  <linearGradient id="activityFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#2563eb" stopOpacity={0.45} />
                    <stop offset="100%" stopColor="#2563eb" stopOpacity={0.05} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} interval={1} />
                <YAxis allowDecimals={false} />
                <Tooltip formatter={(v: any) => [v, 'Documents generated']} />
                <Area type="monotone" dataKey="count" stroke="#2563eb" strokeWidth={2.5}
                  fill="url(#activityFill)" name="Documents generated" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        ) : <EmptyChart message="No documents generated in the last 14 days yet. Generate your first deliverable from the sidebar." />}
      </section>
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card" aria-label="Documents by type chart">
          <h3 className="font-semibold">Documents by type</h3>
          {byType.length ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={byType}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-18} textAnchor="end" height={52} />
                  <YAxis allowDecimals={false} />
                  <Tooltip formatter={(v: any) => [v, 'Documents']} />
                  <Bar dataKey="count" radius={[6, 6, 0, 0]} name="Documents">
                    {byType.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    <LabelList dataKey="count" position="top" fontSize={12} fontWeight={700} />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : <EmptyChart message="No documents yet." />}
        </section>
        <section className="card" aria-label="Review status chart">
          <h3 className="font-semibold">Review status</h3>
          {byStatus.length ? (
            <div className="relative h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={byStatus} dataKey="count" nameKey="name" innerRadius={62} outerRadius={88}
                    paddingAngle={3} label={({ name, count }: any) => `${name}: ${count}`}>
                    {byStatus.map((d) => <Cell key={d.status} fill={STATUS_COLORS[d.status] || '#64748b'} />)}
                  </Pie>
                  <Tooltip formatter={(v: any, name: any) => [v, name]} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
              <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center pb-8">
                <span className="text-3xl font-bold text-navy-900">{data.total_documents}</span>
                <span className="text-xs font-medium uppercase tracking-wide text-slate-500">documents</span>
              </div>
            </div>
          ) : <EmptyChart message="No documents yet." />}
        </section>
      </div>
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card">
          <h3 className="font-semibold">Recent projects</h3>
          <ul className="mt-3 space-y-2">
            {data.recent_projects.map((p) => (
              <li key={p.id} className="flex justify-between gap-2 text-sm">
                <span>{p.name}{p.is_sample && <span className="ml-2 rounded bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800">Sample</span>}</span>
                <span className="shrink-0 text-slate-400">{p.created_at ? new Date(p.created_at).toLocaleDateString() : ''}</span>
              </li>
            ))}
            {data.recent_projects.length === 0 && <li className="text-sm text-slate-500">No projects yet.</li>}
          </ul>
        </section>
        <section className="card">
          <h3 className="font-semibold">Pending review ({data.pending_review.length})</h3>
          <ul className="mt-3 space-y-2">
            {data.pending_review.slice(0, 6).map((d) => (
              <li key={d.id} className="flex items-center justify-between gap-2 text-sm">
                <span className="truncate">{d.title}</span>
                <StatusPill status={d.status} />
              </li>
            ))}
            {data.pending_review.length === 0 && <li className="text-sm text-slate-500">Nothing pending review. Generate a deliverable to get started.</li>}
          </ul>
          <button className="btn-secondary mt-4" onClick={() => setView('library')}>Open documents library</button>
        </section>
      </div>
    </div>
  );
}
