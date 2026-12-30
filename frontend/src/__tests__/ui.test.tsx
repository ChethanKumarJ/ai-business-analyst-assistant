import { fireEvent, render, screen } from '@testing-library/react';
import { PriorityBadge, StatusPill, TypeBadge } from '../components/badges';
import Flowchart from '../components/Flowchart';
import { HealthIndicator } from '../components/Sidebar';
import { ToastProvider, useToast } from '../components/Toast';
import { splitSections } from '../components/DocumentPreview';

test('badges render status, priority, and type', () => {
  render(<><StatusPill status="pending_review" /><PriorityBadge priority="High" /><TypeBadge docType="brd" /></>);
  expect(screen.getByText('pending review')).toBeInTheDocument();
  expect(screen.getByText('High priority')).toBeInTheDocument();
  expect(screen.getByText('brd')).toBeInTheDocument();
});

test('health indicator shows demo mode and unreachable states', () => {
  const { rerender } = render(<HealthIndicator demoMode={true} />);
  expect(screen.getByText(/Backend connected - demo mode/)).toBeInTheDocument();
  rerender(<HealthIndicator demoMode={null} />);
  expect(screen.getByText(/Backend unreachable/)).toBeInTheDocument();
});

test('toast appears on success action', () => {
  function Trigger() {
    const toast = useToast();
    return <button onClick={() => toast('success', 'Document saved.')}>Save</button>;
  }
  render(<ToastProvider><Trigger /></ToastProvider>);
  fireEvent.click(screen.getByText('Save'));
  expect(screen.getByText('Document saved.')).toBeInTheDocument();
});

test('flowchart renders numbered steps as a diagram', () => {
  render(<Flowchart steps={['Submit request', 'Reviewer approves', 'Customer notified']} />);
  expect(screen.getByRole('img', { name: /flowchart with 3 steps/i })).toBeInTheDocument();
  expect(screen.getByText('Submit request')).toBeInTheDocument();
  expect(screen.getByText('Customer notified')).toBeInTheDocument();
});

test('splitSections groups markdown into section cards', () => {
  const { title, sections } = splitSections('# My BRD\n\n## Scope\n\n- In scope item\n\n## Risks\n\n- A risk\n');
  expect(title).toBe('My BRD');
  expect(sections.map((s) => s.heading)).toEqual(['Scope', 'Risks']);
});
