export function StatusPill({ status }: { status: string }) {
  const styles: Record<string, string> = {
    approved: 'bg-emerald-100 text-emerald-800',
    pending_review: 'bg-amber-100 text-amber-800',
    draft: 'bg-slate-200 text-slate-700',
  };
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${styles[status] || styles.draft}`}>
      {status.replace(/_/g, ' ')}
    </span>
  );
}

export function PriorityBadge({ priority }: { priority: string }) {
  const styles: Record<string, string> = {
    high: 'bg-red-100 text-red-800',
    medium: 'bg-amber-100 text-amber-800',
    low: 'bg-sky-100 text-sky-800',
  };
  return (
    <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${styles[priority.toLowerCase()] || styles.medium}`}>
      {priority} priority
    </span>
  );
}

export function TypeBadge({ docType }: { docType: string }) {
  return (
    <span className="rounded-full bg-navy-800 px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wide text-white">
      {docType.replace(/_/g, ' ')}
    </span>
  );
}
