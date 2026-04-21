export interface User {
  id: string;
  email: string;
  name: string;
  role: 'recruit' | 'manager' | 'admin';
  department: string | null;
  start_date: string | null;
  theme_preference: 'light' | 'dark' | 'system';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AuthResponse {
  token: string;
  user: User;
}

export interface ApiError {
  error: { code: string; message: string; details: Record<string, string[]> | null };
}
