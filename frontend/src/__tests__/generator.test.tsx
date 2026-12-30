import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { vi } from 'vitest';
import GeneratorPage from '../pages/GeneratorPage';

test('generator form submits and shows generated document', async () => {
  const doc = {
    id: 1, project_id: 1, doc_type: 'brd', title: 'BRD - Test', status: 'pending_review',
    demo_mode: true, content: { title: 'BRD - Test' },
    content_markdown: '# BRD - Test\n\n## Scope\n\n- In scope item',
  };
  vi.stubGlobal('fetch', vi.fn(async () => ({
    ok: true, status: 201, json: async () => doc,
  })));
  render(<GeneratorPage kind="brd" />);
  fireEvent.change(screen.getByLabelText(/Project name/), { target: { value: 'Test Project' } });
  fireEvent.change(screen.getByLabelText(/Business problem/), { target: { value: 'Manual process is slow' } });
  fireEvent.click(screen.getByRole('button', { name: /Generate Business Requirements/ }));
  await waitFor(() => expect(screen.getByText('BRD - Test')).toBeInTheDocument());
  expect(screen.getByText('Demo mode output')).toBeInTheDocument();
  expect(screen.getByText('Download DOCX')).toBeInTheDocument();
  vi.unstubAllGlobals();
});

test('generator shows backend error', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => ({
    ok: false, status: 422, json: async () => ({ detail: 'Provide a business problem.' }),
  })));
  render(<GeneratorPage kind="criteria" />);
  fireEvent.change(screen.getByLabelText(/Feature or user story/), { target: { value: 'Customer submits payment' } });
  fireEvent.click(screen.getByRole('button', { name: /Generate Acceptance Criteria/ }));
  await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('Provide a business problem.'));
  vi.unstubAllGlobals();
});

test('generator validates required fields inline before calling the API', async () => {
  const fetchMock = vi.fn();
  vi.stubGlobal('fetch', fetchMock);
  render(<GeneratorPage kind="brd" />);
  fireEvent.click(screen.getByRole('button', { name: /Generate Business Requirements/ }));
  await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('Business problem is required.'));
  expect(fetchMock).not.toHaveBeenCalled();
  vi.unstubAllGlobals();
});
