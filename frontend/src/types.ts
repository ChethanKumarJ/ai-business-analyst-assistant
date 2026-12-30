export interface BusinessDocument {
  id: number; project_id: number | null; doc_type: string; title: string;
  content: Record<string, any>; content_markdown: string; status: string;
  demo_mode: boolean; created_at?: string; updated_at?: string;
}
export interface DashboardData {
  total_documents: number; brds_created: number; user_stories_generated: number;
  functional_requirements_generated: number;
  documents_by_type: { type: string; count: number }[];
  documents_by_status?: { status: string; count: number }[];
  generation_activity?: { date: string; label: string; count: number }[];
  recent_projects: { id: number; name: string; is_sample: boolean; created_at: string | null }[];
  pending_review: BusinessDocument[];
}
export interface UploadedDoc {
  id: number; filename: string; file_type: string; size_bytes: number;
  character_count: number; created_at?: string;
}
export type View = 'dashboard' | 'brd' | 'stories' | 'functional' | 'criteria' | 'process' | 'qa' | 'library';
