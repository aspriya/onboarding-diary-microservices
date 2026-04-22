export interface TaskEntry {
  id: string;
  user_id: string;
  date: string;
  title: string;
  description: string | null;
  category: 'Learning' | 'Setup' | 'Meeting' | 'Documentation' | 'Development' | 'Other';
  status: 'NotStarted' | 'InProgress' | 'Completed' | 'Blocked';
  priority: 'Low' | 'Medium' | 'High' | 'Critical';
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface IssueEntry {
  id: string;
  user_id: string;
  date: string;
  title: string;
  description: string;
  severity: 'Low' | 'Medium' | 'High' | 'Critical';
  status: 'Open' | 'InProgress' | 'Resolved' | 'Closed';
  resolution_notes: string | null;
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface FeedbackEntry {
  id: string;
  user_id: string;
  date: string;
  subject: string;
  type: 'Positive' | 'Suggestion' | 'Concern';
  details: string;
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface NoteEntry {
  id: string;
  user_id: string;
  date: string;
  title: string;
  content: string | null;
  tags: string[];
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  limit: number;
  total_pages: number;
}

export interface ChecklistTemplate {
  id: string;
  name: string;
  description: string | null;
  created_by: string;
  is_active: boolean;
  items: ChecklistTemplateItem[];
}

export interface ChecklistTemplateItem {
  id: string;
  title: string;
  description: string | null;
  sort_order: number;
}

export interface AssignedChecklist {
  id: string;
  user_id: string;
  name: string;
  description: string | null;
  completed_at: string | null;
  items: AssignedChecklistItem[];
}

export interface AssignedChecklistItem {
  id: string;
  title: string;
  description: string | null;
  sort_order: number;
  is_completed: boolean;
  completed_at: string | null;
  notes: string | null;
}
