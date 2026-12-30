import { render, screen } from '@testing-library/react';
import { StatCards } from '../pages/Dashboard';
import StoryCard from '../components/StoryCard';

const data = {
  total_documents: 12, brds_created: 4, user_stories_generated: 18,
  functional_requirements_generated: 9, documents_by_type: [],
  documents_by_status: [{ status: 'pending_review', count: 12 }],
  generation_activity: [{ date: '2026-12-29', label: '29 Dec', count: 3 }],
  recent_projects: [], pending_review: [],
};

test('dashboard stat cards show totals', () => {
  render(<StatCards data={data} />);
  expect(screen.getByText('Total documents')).toBeInTheDocument();
  expect(screen.getByText('12')).toBeInTheDocument();
  expect(screen.getByText('BRDs created')).toBeInTheDocument();
  expect(screen.getByText('18')).toBeInTheDocument();
});

test('story card renders story, value, and estimate label', () => {
  render(<StoryCard story={{
    id: 'US-001', role: 'Customer',
    description: 'As a Customer, I want to track my application, so that I know its status.',
    business_value: 'Fewer support tickets', priority: 'High',
    acceptance_criteria: ['Given a customer, when they open tracking, then status is shown.'],
    dependencies: [], story_points: 3,
  }} />);
  expect(screen.getByText(/As a Customer/)).toBeInTheDocument();
  expect(screen.getByText(/3 story points \(estimate\)/)).toBeInTheDocument();
  expect(screen.getByText(/Fewer support tickets/)).toBeInTheDocument();
});
