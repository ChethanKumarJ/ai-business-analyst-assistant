import { useState } from 'react';
import { api } from '../api';
import DocumentPreview from '../components/DocumentPreview';
import StoryCard, { type Story } from '../components/StoryCard';
import type { BusinessDocument } from '../types';
import { useToast } from '../components/Toast';

interface Field { key: string; label: string; placeholder: string; rows?: number; help?: string; required?: boolean }
const COMMON: Field[] = [
  { key: 'project_name', label: 'Project name', placeholder: 'Digital Loan Application Automation', help: 'Used in the document title and project history.' },
  { key: 'business_problem', label: 'Business problem', rows: 3, required: true, help: 'Describe the current pain, who it affects, and its impact.', placeholder: 'Loan applications are processed manually across branches and email, causing delays and inconsistent reviews.' },
  { key: 'project_description', label: 'Project description', rows: 3, help: 'Describe the proposed solution and key integrations.', placeholder: 'A centralized platform where customers apply online, upload documents, and track status in real time.' },
  { key: 'objectives', label: 'Business objectives (one per line)', placeholder: 'Reduce processing time from 5 days to 2 days\nImprove data accuracy to 98%', help: 'One objective per line. Measurable targets work best.', rows: 3 },
  { key: 'stakeholders', label: 'Stakeholders (comma separated)', placeholder: 'Product Owner, Loan Operations Manager, Compliance Officer', help: 'Named stakeholders only. Approvals are never assumed.' },
  { key: 'challenges', label: 'Existing challenges (one per line)', placeholder: 'Missing documents delay processing\nCustomers cannot track status', rows: 3 },
  { key: 'expected_outcomes', label: 'Expected outcomes (one per line)', placeholder: 'Real-time status updates for customers\nAudit trail for every decision', rows: 3 },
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
  const [fieldError, setFieldError] = useState('');
  const toast = useToast();

  async function generate() {
    const missing = config.fields.find((f) => f.required && !(values[f.key] || '').trim());
    const anyInput = config.fields.some((f) => f.key !== 'project_name' && (values[f.key] || '').trim());
    if (missing || !anyInput) {
      setFieldError(missing ? `${missing.label} is required.` : 'Fill in at least one field so the generator has something to work with.');
      return;
    }
    setFieldError(''); setLoading(true); setError('');
    try {
      const payload = { project_name: 'Untitled Project', ...values };
      setDoc(await api.generate(config.endpoint, payload));
      toast('success', 'Document generated and saved to the library.');
    } catch (e: any) { setError(e.message); toast('error', `Generation failed: ${e.message}`); }
    finally { setLoading(false); }
  }
  async function saveStory(updated: Story) {
    if (!doc) return;
    const stories = (doc.content.stories as Story[]).map((s) => (s.id === updated.id ? updated : s));
    const content = { ...doc.content, stories };
    try { setDoc(await api.updateDocument(doc.id, { content } as any)); toast('success', 'Story saved.'); }
    catch (e: any) { setError(e.message); toast('error', `Save failed: ${e.message}`); }
  }
  const stories = (doc?.content?.stories || []) as Story[];
  const criteria = (doc?.content?.criteria || []) as any[];
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">{config.title}</h2>
        <p className="text-sm text-slate-600">{config.intro}</p>
      </div>
      <form className="card grid gap-5 md:grid-cols-2" noValidate onSubmit={(e) => { e.preventDefault(); generate(); }}>
        {config.fields.map((field) => (
          <div key={field.key} className={field.rows ? 'md:col-span-2' : ''}>
            <label htmlFor={`field-${field.key}`} className="block text-sm font-semibold">
              {field.label}{field.required && <span className="text-red-600"> *</span>}
            </label>
            {field.help && <p className="mt-0.5 text-xs font-normal text-slate-500">{field.help}</p>}
            {field.rows
              ? <textarea id={`field-${field.key}`} className="input mt-1.5" rows={field.rows} placeholder={field.placeholder}
                  aria-required={field.required || undefined}
                  value={values[field.key] || ''} onChange={(e) => setValues({ ...values, [field.key]: e.target.value })} />
              : <input id={`field-${field.key}`} className="input mt-1.5" placeholder={field.placeholder}
                  aria-required={field.required || undefined}
                  value={values[field.key] || ''} onChange={(e) => setValues({ ...values, [field.key]: e.target.value })} />}
            {field.rows && (
              <p className="mt-1 text-right text-xs text-slate-400">{(values[field.key] || '').length} characters</p>
            )}
          </div>
        ))}
        <div className="md:col-span-2">
          <button type="submit" className="btn-primary inline-flex items-center gap-2 px-5 py-2.5" disabled={loading} aria-busy={loading}>
            {loading && <span className="spinner" aria-hidden="true" />}
            {loading ? 'Generating...' : `Generate ${config.title.replace(' Generator', '')}`}
          </button>
          {fieldError && <p role="alert" className="mt-3 text-sm font-medium text-red-700">{fieldError}</p>}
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
              <p className="flex items-center gap-2 font-bold text-navy-800">{c.id}<span className="rounded-full bg-sky-100 px-2.5 py-0.5 text-xs font-semibold">{c.title}</span></p>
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
