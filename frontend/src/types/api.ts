export type UserRole = 'citizen' | 'field_engineer' | 'admin' | 'supervisor';

export interface UserProfile {
  id: string;
  organization_id: string;
  first_name: string;
  last_name: string;
  email: string | null;
  phone: string | null;
  roles: UserRole[];
  user_type: string;
  status: string;
  verification_status: string;
}

export interface AuthLoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_at: string;
  user: UserProfile;
}

export interface Complaint {
  id: string;
  tracking_code: string;
  title: string;
  description: string;
  status: 'SUBMITTED' | 'TRIAGED' | 'WORK_ORDER_ASSIGNED' | 'IN_PROGRESS' | 'CLOSED' | 'REJECTED';
  latitude: number | null;
  longitude: number | null;
  address_text: string | null;
  created_at: string;
  updated_at: string;
}

export interface WorkOrderTicket {
  id: string;
  ticket_number: string;
  title: string;
  status: 'CREATED' | 'ASSIGNED' | 'IN_PROGRESS' | 'CLOSED' | 'REOPENED';
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  estimated_cost: number | null;
  due_date: string | null;
  assigned_engineer_id: string | null;
  created_at: string;
}

export interface DashboardOverview {
  total_complaints: number;
  pending_complaints: number;
  total_hazard_cases: number;
  critical_hazard_cases: number;
  total_tickets: number;
  tickets_in_progress: number;
  tickets_closed: number;
  avg_resolution_time_hours: number;
  active_engineers_count: number;
  budget_allocated: number;
  budget_spent: number;
}
