import { useState } from 'react';
export interface Story {
  id: string; role: string; description: string; business_value: string;
  priority: string; acceptance_criteria: string[]; dependencies: string[];
  story_points: number; story_points_note?: string;
}
export default function StoryCard({ story, onSave }: { story: Story; onSave?: (s: Story) => void }) {
  const [draft, setDraft] = useState(story);
  const [editing, setEditing] = useState(false);
  return (
    <article className="card" aria-label={`User story ${story.id}`}>
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-bold text-navy-800">{story.id}</span>
        <span className="rounded-full bg-sky-100 px-2 py-0.5 text-xs font-semibold">{story.priority} priority</span>
        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs">{story.story_points} story points (estimate)</span>
      </div>
      {editing ? (
        <div className="mt-3 space-y-2">
          <label className="block text-xs font-semibold">Description
            <textarea aria-label="Story description" className="input mt-1" value={draft.description}
              onChange={(e) => setDraft({ ...draft, description: e.target.value })} /></label>
          <label className="block text-xs font-semibold">Business value
            <textarea aria-label="Business value" className="input mt-1" value={draft.business_value}
              onChange={(e) => setDraft({ ...draft, business_value: e.target.value })} /></label>
          <button className="btn-primary" onClick={() => { onSave?.(draft); setEditing(false); }}>Save story</button>
        </div>
      ) : (
        <>
          <p className="mt-2 text-sm font-medium">{draft.description}</p>
          <p className="mt-1 text-sm text-slate-600">Business value: {draft.business_value}</p>
          <ul className="mt-2 space-y-1">
            {draft.acceptance_criteria.map((c, i) => <li key={i} className="ml-5 list-disc text-sm">{c}</li>)}
          </ul>
          {draft.dependencies.length > 0 && (
            <p className="mt-2 text-xs text-slate-500">Dependencies: {draft.dependencies.join(', ')}</p>)}
          <button className="btn-secondary mt-3" onClick={() => setEditing(true)}>Edit story</button>
        </>
      )}
    </article>
  );
}
