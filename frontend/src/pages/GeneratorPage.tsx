import { useState } from 'react';
import { api } from '../api';
import DocumentPreview from '../components/DocumentPreview';
import StoryCard, { type Story } from '../components/StoryCard';
import type { BusinessDocument } from '../types';

interface Field { key: string; label: string; placeholder: string; rows?: number }
const COMMON: Field[] = [
  { key: 'project_name', label: 'Project name', placeholder: 'Customer Onboarding Improvement' },
  { key: 'business_problem', label: 'Business problem', placeholder: 'What problem are we solving, and for whom?', rows: 3 },
  { key: 'project_description', label: 'Project description', placeholder: 'Describe the proposed project or solution.', rows: 3 },
  { key: 'objectives', label: 'Business objectives (one per line)', placeholder: 'Reduce onboarding time\nIncrease completion rate', rows: 3 },
  { key: 'stakeholders', label: 'Stakeholders (comma separated)', placeholder: 'Product Owner, Operations Lead, Compliance Officer' },
  { key: 'challenges', label: 'Existing challenges (one per line)', placeholder: 'Manual document checks\nNo status visibility', rows: 3 },
  { key: 'expected_outcomes', label: 'Expected outcomes (one per line)', placeholder: 'Onboarding in one session\nFewer support tickets', rows: 3 },
];
export const CONFIGS: Record<string, { title: string; intro: string; endpoint: string; fields: Field[] }> = {
  brd: { title: 'Business Requirements Generator', endpoint: 'brd',
    intro: 'Turn a business problem into a structured BRD with scope, requirements, rules, risks, assumptions, and open questions.',
    fields: COMMON },
  stories: { title: 'User Story Generator', endpoint: 'user-stories',
    intro: 'Generate Agile user stories with acceptance criteria, dependencies, and story points marked as estimates.',
    fields: COMMON },
  functional: { title: 'Functional Requirements Generator', endpoint: 'functional-requirements',
    intro: 'Generate structured functional requirements with justification, source stakeholder, priority, and acceptance criteria.',
    fields: COMMON },
  criteria: { title: 'Acceptance Criteria Generator', endpoint: 'acceptance-criteria',
    intro: 'Generate editable Given/When/Then acceptance criteria for a feature or user story.',
    fields: [
      { key: 'project_name', label: 'Project name', placeholder: 'Payments Platform' },
      { key: 'feature', label: 'Feature or user story', placeholder: 'A registered customer submits a valid payment', rows: 3 },
      { key: 'stakeholders', label: 'Stakeholders (comma separated)', placeholder: 'Product Owner, QA Lead' },
    ] },
  process: { title: 'Process Documentation', endpoint: 'process-docs',
    intro: 'Generate AS-IS and TO-BE process descriptions, gap analysis, recommendations, and a Mermaid flowchart.',
    fields: [
      { key: 'project_name', label: 'Project name', placeholder: 'Claims Intake Automation' },
      { key: 'business_problem', label: 'Business problem', placeholder: 'Claims intake is slow and error prone.', rows: 2 },
      { key: 'current_process', label: 'Current process - AS-IS (one step per line)', placeholder: 'Claim received by email\nAnalyst re-keys data\nApproval chased by email', rows: 4 },
      { key: 'future_process', label: 'Future process - TO-BE (one step per line, optional)', placeholder: 'Guided claim form with validation\nAutomatic routing to reviewer', rows: 4 },
      { key: 'stakeholders', label: 'Stakeholders (comma separated)', placeholder: 'Claims Manager, Operations Lead' },
    ] },
};

export default function GeneratorPage({ kind }: { kind: string }) {
  const config = CONFIGS[kind];
  const [values, setValues] = useState<Record<string, string>>({});
  const [doc, setDoc] = useState<BusinessDocument | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function generate() {
    setLoading(true); setError('');
    try {
      const payload = { project_name: 'Untitled Project', ...values };
      setDoc(await api.generate(config.endpoint, payload));
    } catch (e: any) { setError(e.message); } finally { setLoading(false); }
  }
  async function saveStory(updated: Story) {
    if (!doc) return;
    const stories = (doc.content.stories as Story[]).map((s) => (s.id === updated.id ? updated : s));
    const content = { ...doc.content, stories };
    try { setDoc(await api.updateDocument(doc.id, { content } as any)); }
    catch (e: any) { setError(e.message); }
  }
  const stories = (doc?.content?.stories || []) as Story[];
  const criteria = (doc?.content?.criteria || []) as any[];
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">{config.title}</h2>
        <p className="text-sm text-slate-600">{config.intro}</p>
      </div>
      <form className="card grid gap-4 md:grid-cols-2" onSubmit={(e) => { e.preventDefault(); generate(); }}>
        {config.fields.map((field) => (
          <label key={field.key} className={`block text-sm font-semibold ${field.rows ? 'md:col-span-2' : ''}`}>
            {field.label}
            {field.rows
              ? <textarea className="input mt-1" rows={field.rows} placeholder={field.placeholder}
                  value={values[field.key] || ''} onChange={(e) => setValues({ ...values, [field.key]: e.target.value })} />
              : <input className="input mt-1" placeholder={field.placeholder}
                  value={values[field.key] || ''} onChange={(e) => setValues({ ...values, [field.key]: e.target.value })} />}
          </label>
        ))}
        <div className="md:col-span-2">
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? 'Generating...' : `Generate ${config.title.replace(' Generator', '')}`}
          </button>
          {error && <p role="alert" className="mt-3 text-sm font-medium text-red-700">{error}</p>}
        </div>
      </form>
      {stories.length > 0 && (
        <div className="grid gap-4 lg:grid-cols-2">
          {stories.map((s) => <StoryCard key={s.id} story={s} onSave={saveStory} />)}
        </div>
      )}
      {criteria.length > 0 && (
        <div className="grid gap-4 lg:grid-cols-2">
          {criteria.map((c) => (
            <article key={c.id} className="card">
              <p className="font-bold text-navy-800">{c.id} - {c.title}</p>
              <p className="mt-2 text-sm"><strong>Given</strong> {c.given},</p>
              <p className="text-sm"><strong>When</strong> {c.when},</p>
              <p className="text-sm"><strong>Then</strong> {c.then}.</p>
            </article>
          ))}
        </div>
      )}
      {doc && <DocumentPreview doc={doc} onChanged={setDoc} onRegenerate={generate} />}
    </div>
  );
}
