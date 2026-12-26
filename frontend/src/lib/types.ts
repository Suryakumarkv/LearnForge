export interface Subtopic {
  id: string;
  topic_id: string;
  title: string;
  is_completed: boolean;
  order_index: number;
}

export type TopicStatus =
  | "Not Started"
  | "In Progress"
  | "Completed"
  | "Needs Revision"
  | "Blocked";

export interface Topic {
  id: string;
  phase_id: string;
  module_id: string;
  title: string;
  description: string;
  difficulty: string;
  estimated_minutes: number;
  prerequisites: string[];
  practice_tasks: string[];
  project_assignment: string;
  status: TopicStatus;
  actual_minutes_spent: number;
  personal_notes: string;
  revision_status: string;
  completed_at: string | null;
  order_index: number;
  subtopics: Subtopic[];
}

export interface Module {
  id: string;
  phase_id: string;
  title: string;
  description: string;
  order_index: number;
  topics: Topic[];
}

export interface RoadmapPhase {
  id: string;
  phase_number: number;
  title: string;
  description: string;
  project_assignment: string;
  total_topics: number;
  completed_topics: number;
  in_progress_topics: number;
  progress_percentage: number;
  total_estimated_minutes: number;
  actual_minutes_spent: number;
  modules: Module[];
}

export interface Roadmap {
  id: string;
  domain_slug: string;
  target_role: string;
  title: string;
  description: string;
  duration_months: number;
  total_topics: number;
  completed_topics: number;
  progress_percentage: number;
  phases: RoadmapPhase[];
}

export interface DomainRoadmapSummary {
  id: string;
  domain_slug: string;
  target_role: string;
  title: string;
  description: string;
  duration_months: number;
  phases_count: number;
  total_topics: number;
  completed_topics: number;
  progress_percentage: number;
}

export interface LearningResource {
  id: string;
  phase_id: string | null;
  topic_id: string | null;
  domain_slug?: string | null;
  domain_title?: string | null;
  title: string;
  url: string;
  platform: string;
  resource_type: string;
  completion_status: "Not Started" | "In Progress" | "Completed";
  personal_rating: number | null;
  is_bookmarked: boolean;
  url_verified: boolean;
  verification_note: string;
  notes: string;
  created_at: string;
}

export type DSAStatus =
  | "Not Started"
  | "Attempted"
  | "Solved"
  | "Needs Revision"
  | "Re-solved"
  | "Mastered";

export interface DSASourceMapping {
  id: string;
  source_sheet: "striver_a2z" | "neetcode_150";
  sheet_section: string;
  sheet_step: string;
  sheet_order: number;
  is_completed_in_sheet: boolean;
}

export interface DSAAttempt {
  id: string;
  problem_id: string;
  language: string;
  outcome: string;
  time_taken_minutes: number;
  time_complexity: string;
  space_complexity: string;
  solution_explanation: string;
  code_snippet: string;
  confidence_score: number;
  created_at: string;
}

export interface DSAProblem {
  id: string;
  canonical_slug: string;
  title: string;
  leetcode_number: number | null;
  leetcode_url: string;
  needs_url_verification: boolean;
  difficulty: "Easy" | "Medium" | "Hard";
  topic: string;
  subtopic: string;
  youtube_url: string;
  youtube_channel: string;
  status: DSAStatus;
  preferred_language: string;
  java_solution_notes: string;
  time_complexity: string;
  space_complexity: string;
  attempt_count: number;
  confidence_score: number;
  personal_notes: string;
  github_commit_ref: string;
  last_attempted_at: string | null;
  last_revision_at: string | null;
  source_mappings: DSASourceMapping[];
  attempts: DSAAttempt[];
}

export interface DSAStats {
  total_problems: number;
  solved_problems: number;
  remaining_problems: number;
  completion_percentage: number;
  total_attempts: number;
  needs_verification_count: number;
  sheets: Array<{
    sheet: string;
    label: string;
    total: number;
    solved: number;
    percentage: floatNumber;
  }>;
  topics: Array<{
    topic: string;
    total: number;
    solved: number;
    percentage: number;
  }>;
  difficulties: Array<{
    difficulty: string;
    total: number;
    solved: number;
    percentage: number;
  }>;
}

type floatNumber = number;

export interface MockInterview {
  duration_minutes: number;
  focus_topics: string[];
  problems: DSAProblem[];
}

export interface DailyTask {
  id: string;
  daily_plan_id: string;
  category: string;
  title: string;
  description: string;
  scheduled_time: string;
  estimated_minutes: number;
  actual_minutes: number;
  is_completed: boolean;
  completed_at: string | null;
  rolled_over_from: string | null;
  related_topic_id: string | null;
  related_dsa_problem_id: string | null;
  related_project_task_id: string | null;
  order_index: number;
}

export interface DailyPlan {
  id: string;
  plan_date: string;
  target_minutes: number;
  ai_minutes_planned: number;
  dsa_minutes_planned: number;
  project_minutes_planned: number;
  notes: string;
  completion_percentage: number;
  completed_tasks_count: number;
  total_tasks_count: number;
  actual_minutes_logged: number;
  tasks: DailyTask[];
  recommended_ai: {
    topic_id: string | null;
    phase_title: string;
    topic_title: string;
    practice_task: string;
    udemy_url: string;
    youtube_url: string;
    docs_url: string;
  } | null;
  recommended_dsa: Array<{
    id: string;
    title: string;
    topic: string;
    difficulty: string;
    leetcode_url: string;
    youtube_url: string;
    status: string;
    sheets: string[];
  }>;
  recommended_project_task: string;
}

export interface StudySession {
  id: string;
  category: string;
  title: string;
  started_at: string;
  ended_at: string | null;
  duration_minutes: number;
  is_active: boolean;
  topic_id: string | null;
  dsa_problem_id: string | null;
  notes: string;
}

export interface RevisionItem {
  id: string;
  item_type: "topic" | "dsa";
  topic_id: string | null;
  dsa_problem_id: string | null;
  title: string;
  stage_index: number;
  interval_days: number;
  due_date: string;
  last_reviewed_at: string | null;
  last_rating: string;
  status: string;
  review_count: number;
  success_count: number;
  notes: string;
}

export interface RevisionCenter {
  due_today: RevisionItem[];
  overdue: RevisionItem[];
  upcoming: RevisionItem[];
  mastered: RevisionItem[];
  weak: RevisionItem[];
  success_rate: number;
}

export interface NotificationItem {
  id: string;
  category: string;
  title: string;
  message: string;
  action_url: string;
  is_read: boolean;
  snoozed_until: string | null;
  created_at: string;
}

export interface ReminderRule {
  id: string;
  title: string;
  category: string;
  reminder_time: string;
  days_of_week: string[];
  browser_push_enabled: boolean;
  in_app_enabled: boolean;
  is_enabled: boolean;
  last_triggered_date: string | null;
}

export interface GitHubRepository {
  id: string;
  github_repo_id: string;
  name: string;
  full_name: string;
  html_url: string;
  description: string;
  primary_language: string;
  is_private: boolean;
  is_tracked: boolean;
  linked_project_id: string | null;
  last_pushed_at: string | null;
}

export interface GitHubActivity {
  connected: boolean;
  account: {
    id: string;
    github_user_id: string;
    username: string;
    avatar_url: string;
    profile_url: string;
    last_synced_at: string | null;
  } | null;
  oauth_configured: boolean;
  total_commits: number;
  commits_today: number;
  push_events_count: number;
  tracked_repos_count: number;
  pushed_today: boolean;
  last_push_at: string | null;
  heatmap: Array<{ date: string; count: number }>;
  weekly_stats: Array<{ week_start: string; commits: number; push_events: number }>;
  recent_events: Array<{
    id: string;
    event_type: string;
    repo_full_name: string;
    commit_count: number;
    occurred_at: string;
  }>;
  recent_commits: Array<{
    id: string;
    sha: string;
    repo_full_name: string;
    message: string;
    commit_url: string;
    committed_at: string;
    linked_project_id: string | null;
    linked_daily_task_id: string | null;
  }>;
}

export type KanbanStatus =
  | "Backlog"
  | "To Do"
  | "In Progress"
  | "Testing"
  | "Completed";

export interface ProjectMilestone {
  id: string;
  project_id: string;
  title: string;
  due_date: string | null;
  is_completed: boolean;
  order_index: number;
}

export interface ProjectTask {
  id: string;
  project_id: string;
  title: string;
  description: string;
  status: KanbanStatus;
  priority: string;
  order_index: number;
}

export interface ProjectItem {
  id: string;
  phase_id: string | null;
  domain_slug?: string;
  title: string;
  description: string;
  tech_stack: string[];
  github_repo_url: string;
  demo_url: string;
  documentation: string;
  start_date: string | null;
  target_completion_date: string | null;
  status: KanbanStatus;
  order_index: number;
  progress_percentage: number;
  milestones: ProjectMilestone[];
  tasks: ProjectTask[];
}

export interface DashboardStats {
  overall_progress: number;
  ai_engineering_progress: number;
  java_dsa_progress: number;
  problems_solved: number;
  problems_remaining: number;
  total_study_hours: number;
  current_streak_days: number;
  github_contributions: number;
  github_pushed_today: boolean;
  projects_completed: number;
  total_projects: number;
}

export interface AnalyticsData {
  range_days: number;
  total_learning_hours: number;
  weekly_learning_hours: number;
  monthly_learning_hours: number;
  ai_completion_percentage: number;
  dsa_completion_percentage: number;
  problems_solved: number;
  easy_solved: number;
  medium_solved: number;
  hard_solved: number;
  github_commits: number;
  github_push_events: number;
  projects_completed: number;
  revision_success_rate: number;
  daily_streak: number;
  consistency_score: number;
  study_distribution: Array<{ name: string; minutes: number }>;
  weekly_study_hours: Array<{
    week_start: string;
    ai_hours: number;
    dsa_hours: number;
    project_hours: number;
    total_hours: number;
  }>;
  monthly_activity: Array<{
    month: string;
    study_hours: number;
    problems_solved: number;
    commits: number;
  }>;
  dsa_weekly_trend: Array<{ week_start: string; solved: number }>;
  activity_heatmap: Array<{
    date: string;
    activity_score: number;
    study_minutes: number;
    problems_solved: intNumber;
    commits: number;
  }>;
  roadmap_completion: Array<{
    phase_number: number;
    title: string;
    completed: number;
    total: number;
    percentage: number;
  }>;
  topic_strengths: Array<{
    topic: string;
    solved: number;
    total: number;
    percentage: number;
  }>;
}

type intNumber = number;

export interface BackendPlanConfig {
  id: string;
  start_date: string;
  current_week: number;
  daily_backend_minutes: number;
  daily_dsa_minutes: number;
  daily_project_minutes: number;
  daily_revision_minutes: number;
}

export interface BackendMilestone {
  id: string;
  month_number: number;
  month_title: string;
  title: string;
  order_index: number;
  is_completed: boolean;
  completed_at: string | null;
}

export interface BackendMilestoneMonthGroup {
  month_number: number;
  month_title: string;
  completed_count: number;
  total_count: number;
  milestones: BackendMilestone[];
}

export interface BackendSkillItem {
  id: string;
  section_type: string;
  section_key: string;
  item_key: string;
  title: string;
  is_completed: boolean;
  notes: string;
  completed_at: string | null;
}

export interface BackendSkillPillar {
  number: string;
  key: string;
  title: string;
  summary: string;
  completed_count: number;
  total_count: number;
  progress_percentage: number;
  items: BackendSkillItem[];
}

export interface BackendWeekSequence {
  week_number: number;
  label: string;
  range: string;
  title: string;
  daily_backend_deliverable: {
    title: string;
    description: string;
    acceptance_criteria: string;
  };
  items: BackendSkillItem[];
}

export interface BackendMonthSequence {
  month: number;
  badge: string;
  title: string;
  milestone: string;
  deliverable_title: string;
  deliverable_items: string[];
  completed_topics: number;
  total_topics: number;
  progress_percentage: number;
  weeks: BackendWeekSequence[];
}

export interface BackendFlagshipProject {
  id: string | null;
  level: string;
  title: string;
  demonstrates: string;
  description: string;
  tech_stack: string[];
  highlights: string[];
  status: string;
  progress_percentage: number;
}

export interface BackendCuratedResource {
  subject: string;
  title: string;
  url: string;
  platform: string;
  resource_type: string;
  completion_status: string;
  is_bookmarked: boolean;
}

export interface BackendTargetStandard {
  id: string;
  skill: string;
  target: string;
  is_completed: boolean;
}

export interface DailyDeliverable {
  id: string;
  deliverable_date: string;
  week_number: number;
  month_number: number;
  track: "backend" | "dsa" | "project" | "revision";
  title: string;
  description: string;
  acceptance_criteria: string;
  estimated_minutes: number;
  actual_minutes: number;
  is_completed: boolean;
  proof_note: string;
  github_url: string;
  completed_at: string | null;
  is_custom: boolean;
  order_index: number;
}

export interface DailyDeliverablesDay {
  deliverable_date: string;
  current_week: number;
  current_month: number;
  week_title: string;
  month_deliverable_title: string;
  completed_count: number;
  total_count: number;
  completion_percentage: number;
  total_estimated_minutes: number;
  total_actual_minutes: number;
  items: DailyDeliverable[];
}

export interface Backend6MRoadmap {
  overview: {
    title: string;
    subtitle: string;
    primary_stack: string;
    interview_language: string;
    daily_commitment: string;
    duration: string;
    expected_outcome: string;
    recommendation_summary: string;
    advantages: string[];
    technology_priority: Array<{
      stack: string;
      priority: string;
      focus: string;
    }>;
    daily_routine: Array<{
      track: string;
      label: string;
      focus: string;
      minutes: number;
    }>;
    weekly_target: string[];
  };
  config: BackendPlanConfig;
  overall_milestone_progress: number;
  milestones_completed: number;
  milestones_total: number;
  overall_skill_progress: number;
  skills_completed: number;
  skills_total: number;
  milestone_months: BackendMilestoneMonthGroup[];
  skill_pillars: BackendSkillPillar[];
  months_sequence: BackendMonthSequence[];
  flagship_projects: BackendFlagshipProject[];
  java_track: {
    advice: string;
    areas: Array<{ area: string; cover: string }>;
  };
  curated_resources: BackendCuratedResource[];
  target_standards: BackendTargetStandard[];
  today_deliverables: DailyDeliverablesDay;
}

export type ApplicationStatus =
  | "Interested"
  | "Applied"
  | "Online Assessment"
  | "Technical Interview"
  | "Managerial Interview"
  | "HR Interview"
  | "Offer Received"
  | "Rejected"
  | "Withdrawn";

export type WorkMode = "Remote" | "Hybrid" | "Onsite";

export type InterviewOutcome =
  | "Scheduled"
  | "Passed"
  | "Pending"
  | "Failed"
  | "Cancelled"
  | "Rescheduled";

export type PrepCategory =
  | "DSA Question"
  | "LeetCode Problem"
  | "System Design"
  | "LLD"
  | "Backend Interview"
  | "Interview Experience"
  | "Technical Documentation"
  | "YouTube Tutorial"
  | "Personal Note";

export interface CompanyItem {
  id: string;
  name: string;
  careers_url: string;
  website_url: string;
  industry: string;
  location: string;
  notes: string;
  applications_count: number;
  resources_count: number;
  created_at: string;
}

export interface StatusHistoryItem {
  id: string;
  application_id: string;
  from_status: string | null;
  to_status: string;
  note: string;
  changed_at: string;
}

export interface InterviewItem {
  id: string;
  application_id: string;
  company_id: string;
  company_name: string;
  job_title: string;
  interview_round: string;
  scheduled_at: string;
  duration_minutes: number;
  meeting_link: string;
  preparation_notes: string;
  reminder_enabled: boolean;
  reminder_minutes_before: number;
  feedback: string;
  outcome: InterviewOutcome;
  created_at: string;
}

export interface PrepResourceItem {
  id: string;
  company_id: string;
  application_id: string | null;
  company_name: string;
  job_title: string;
  category: PrepCategory;
  title: string;
  url: string;
  notes: string;
  is_completed: boolean;
  created_at: string;
}

export interface JobApplicationSummary {
  id: string;
  company_id: string;
  company_name: string;
  job_title: string;
  job_description: string;
  job_posting_url: string;
  company_careers_url: string;
  location: string;
  work_mode: WorkMode;
  salary_package: string;
  date_applied: string;
  status: ApplicationStatus;
  personal_notes: string;
  interviews_count: number;
  resources_count: number;
  created_at: string;
  updated_at: string;
}

export interface JobApplicationDetail extends JobApplicationSummary {
  status_history: StatusHistoryItem[];
  interviews: InterviewItem[];
  prep_resources: PrepResourceItem[];
}

export interface JobDashboard {
  total_applications: number;
  applications_in_progress: number;
  interviews_scheduled: number;
  offers_received: number;
  rejected_applications: number;
  upcoming_interviews: InterviewItem[];
  recent_applications: JobApplicationSummary[];
}

export interface JobAnalytics {
  total_applications: number;
  applications_in_progress: number;
  interviews_scheduled: number;
  interview_conversion_rate: number;
  offers_received: number;
  rejected_applications: number;
  withdrawn_applications: number;
  applications_over_time: Array<{ period: string; count: number }>;
  applications_by_status: Array<{ status: string; count: number }>;
  company_distribution: Array<{ company_name: string; count: number }>;
  upcoming_interviews: InterviewItem[];
}

export interface CompanySummaryItem {
  slug: string;
  name: string;
  total_questions: number;
  easy_count: number;
  medium_count: number;
  hard_count: number;
  solved_count: number;
  count_30d: number;
  count_3m: number;
  count_6m: number;
  count_more_than_6m: number;
}

export interface CompanyDirectoryResponse {
  total_companies: number;
  filtered_companies: number;
  total_unique_problems: number;
  items: CompanySummaryItem[];
}

export interface CompanyQuestionItem {
  slug: string;
  title: string;
  leetcode_url: string;
  difficulty: "Easy" | "Medium" | "Hard" | string;
  frequency: number;
  acceptance_rate: number;
  topics: string[];
  timeframes: string[];
  status: string;
  dsa_problem_id: string | null;
  preferred_language: string;
  attempt_count: number;
  youtube_url: string;
}

export interface CompanyQuestionsResponse {
  company: CompanySummaryItem;
  total_matching: number;
  available_topics: string[];
  questions: CompanyQuestionItem[];
}
