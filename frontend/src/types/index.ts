export type UserRole = 'ADMIN' | 'MANAGER' | 'MEMBER'
export type ProjectStatus = 'PLANNING' | 'ACTIVE' | 'ON_HOLD' | 'COMPLETED'
export type TaskStatus = 'TODO' | 'IN_PROGRESS' | 'DONE'
export type TaskPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'

export interface User {
  id: number
  username?: string
  email: string
  first_name: string
  last_name: string
  name: string
  role: UserRole
  job_title: string
  avatar_url: string
  is_active?: boolean
  date_joined?: string
}

export interface TaskCounts {
  total: number
  todo: number
  in_progress: number
  done: number
}

export interface Project {
  id: number
  name: string
  description: string
  status: ProjectStatus
  color: string
  start_date: string
  end_date: string
  manager: User
  members: User[]
  member_count: number
  progress: number
  task_counts: TaskCounts
  created_at: string
  updated_at: string
}

export interface ProjectPayload {
  name: string
  description: string
  status: ProjectStatus
  color: string
  start_date: string
  end_date: string
  manager_id?: number
  member_ids?: number[]
}

export interface Task {
  id: number
  project: number
  project_name: string
  title: string
  description: string
  status: TaskStatus
  priority: TaskPriority
  due_date: string | null
  assigned_to: User | null
  created_by: User
  position: number
  comments_count: number
  created_at: string
  updated_at: string
}

export interface TaskPayload {
  project: number
  title: string
  description: string
  status: TaskStatus
  priority: TaskPriority
  due_date: string | null
  assigned_to_id: number | null
}

export interface Comment {
  id: number
  task: number
  author: User
  body: string
  created_at: string
  updated_at: string
}

export interface Activity {
  id: number
  actor: User | null
  action: string
  entity_type: string
  entity_id: number | null
  metadata: Record<string, string | number | boolean | null>
  created_at: string
}

export interface DashboardSummary {
  projects: number
  total_tasks: number
  completed_tasks: number
  in_progress_tasks: number
  overdue_tasks: number
  completion_rate: number
}

export interface ProjectProgress {
  id: number
  name: string
  status: ProjectStatus
  color: string
  progress: number
  end_date: string
  manager: string
}

export interface DashboardData {
  summary: DashboardSummary
  tasks_by_status: Record<TaskStatus, number>
  tasks_by_priority: Record<TaskPriority, number>
  project_progress: ProjectProgress[]
  upcoming_deadlines: Task[]
  recent_activity: Activity[]
}

export interface AuthResponse {
  access: string
  user: User
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ApiErrorPayload {
  status?: number
  message?: string
  detail?: string
  errors?: Record<string, string[] | string> | string
}
