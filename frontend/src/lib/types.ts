// ── Core Types for DSir Platform ──

export interface User {
  id: string;
  email: string;
  username: string;
  display_name: string;
  avatar_url: string | null;
  bio: string | null;
  role: "student" | "teacher" | "admin" | "superadmin";
  email_verified: boolean;
  /** Saved first exam date (YYYY-MM-DD); null means the default, 14 February 2027. */
  exam_date?: string | null;
  last_login_at: string | null;
  created_at: string;
}

export interface UserStats {
  total_xp: number;
  current_level: number;
  current_streak: number;
  longest_streak: number;
  lessons_completed: number;
  exercises_completed: number;
  projects_completed: number;
  total_time_spent_seconds: number;
}

export interface Course {
  id: string;
  title: string;
  slug: string;
  description: string;
  long_description: string | null;
  learning_objectives: string[] | null;
  prerequisites: string[] | null;
  difficulty: string;
  estimated_duration_minutes: number | null;
  status: string;
  image_url: string | null;
  thumbnail_url: string | null;
  language: string;
  skill_tags: string[] | null;
  module_count: number;
  lesson_count: number;
  enrollment_count: number;
  rating_average: number;
  rating_count: number;
  is_featured: boolean;
  is_free: boolean;
  author_id: string | null;
  created_at: string;
  updated_at: string;
  published_at: string | null;
  exercise_count?: number | null;
}

export interface PaceChapter {
  course_title: string;
  course_slug: string;
  module_title: string;
  lesson_slug: string | null;
  lessons_this_week: number;
  remaining_lessons: number;
}

export interface SubjectPace {
  course_title: string;
  course_slug: string;
  chapter_count: number;
  chapters_done: number;
  lesson_count: number;
  lessons_done: number;
}

export interface PaceNextLesson {
  course_title: string;
  course_slug: string;
  module_title: string;
  lesson_title: string;
  lesson_slug: string;
  description: string | null;
  objectives: string[];
  lesson_number: number;
  lessons_in_chapter: number;
}

export interface ExamPace {
  exam_date: string;
  days_left: number;
  weeks_left: number;
  /** "revise" in the last three weeks before the first paper, else "learn". */
  phase?: "learn" | "revise";
  total_chapters: number;
  chapters_done: number;
  total_lessons: number;
  lessons_done: number;
  lessons_per_week: number;
  lessons_per_day: number;
  this_week_lessons: number;
  this_week_chapters: PaceChapter[];
  next_lesson: PaceNextLesson | null;
  subjects: SubjectPace[];
}

export interface CourseListItem {
  id: string;
  title: string;
  slug: string;
  description: string;
  difficulty: string;
  estimated_duration_minutes: number | null;
  image_url: string | null;
  thumbnail_url: string | null;
  skill_tags: string[] | null;
  module_count: number;
  lesson_count: number;
  enrollment_count: number;
  rating_average: number;
  rating_count: number;
  is_featured: boolean;
  is_free: boolean;
  published_at: string | null;
}

export interface Module {
  id: string;
  course_id: string;
  title: string;
  slug: string;
  description: string | null;
  learning_objectives: string[] | null;
  display_order: number;
  lesson_count: number;
  estimated_duration_minutes: number | null;
  // Present on the course modules endpoint so a module can link into its first lesson.
  lessons?: LessonListItem[];
}

export interface LessonListItem {
  id: string;
  module_id: string;
  title: string;
  slug: string;
  description: string | null;
  difficulty: string;
  estimated_duration_minutes: number | null;
  display_order: number;
  is_free_preview: boolean;
  status: string;
}

export interface CourseStructure {
  id: string;
  course_id: string;
  title: string;
  slug: string;
  description: string | null;
  learning_objectives: string[] | null;
  display_order: number;
  lesson_count: number;
  estimated_duration_minutes: number | null;
  lessons: LessonListItem[];
}

export interface UserNote {
  id: string;
  lesson_id: string;
  content: string;
  is_private: boolean;
  created_at: string;
  updated_at: string;
}

export interface Certificate {
  id: string;
  course_id: string;
  certificate_number: string;
  issued_at: string;
  course_title: string;
  course_slug: string;
}

export interface Lesson {
  id: string;
  module_id: string;
  title: string;
  slug: string;
  description: string | null;
  content: string;
  content_markdown: string;
  learning_objectives: string[] | null;
  difficulty: string;
  estimated_duration_minutes: number | null;
  display_order: number;
  skill_tags: string[] | null;
  is_free_preview: boolean;
  version: number;
  status: string;
  published_at: string | null;
  created_at: string;
}

export interface Exercise {
  id: string;
  lesson_id: string | null;
  title: string;
  description: string;
  instructions: string;
  exercise_type: string;
  difficulty: string;
  starter_code: string | null;
  skill_tags: string[] | null;
  estimated_duration_minutes: number | null;
  points: number;
  hints_count: number;
  /** Subject the question belongs to, filled by the exercise list. */
  course_title?: string | null;
  course_slug?: string | null;
}

export interface PracticeSubject {
  slug: string;
  title: string;
  exercise_count: number;
}

export interface Submission {
  id: string;
  exercise_id: string;
  status: string;
  score: number | null;
  execution_time_ms: number | null;
  error_message: string | null;
  hints_used: number;
  attempt_number: number;
  submitted_at: string;
}

export interface Enrollment {
  id: string;
  course: Course;
  progress_percentage: number;
  is_completed: boolean;
  completed_at: string | null;
  enrolled_at: string;
  last_accessed_at: string;
}

export interface Dashboard {
  user: User;
  stats: UserStats;
  continue_learning: Enrollment[];
  recent_activity: ActivityItem[];
  daily_goal: DailyGoal | null;
  achievements: Achievement[];
  recommended_courses: CourseListItem[];
}

export interface ActivityItem {
  type: string;
  title: string;
  lesson_id?: string;
  at: string | null;
}

export interface DailyGoal {
  target_minutes: number;
  target_lessons: number;
  target_exercises: number;
  actual_minutes: number;
  actual_lessons: number;
  actual_exercises: number;
  is_completed: boolean;
}

export interface Achievement {
  id: string;
  name: string;
  description: string;
  icon: string;
  category: string;
  xp_reward: number;
  unlocked_at: string | null;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

export interface Flashcard {
  id: string;
  front_content: string;
  back_content: string;
  status: string;
  ease_factor: number;
  interval_days: number;
  repetitions: number;
  next_review_at: string | null;
}

export interface AIConversation {
  id: string;
  assistant_type: string;
  title: string | null;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface AIMessage {
  id: string;
  role: string;
  content: string;
  /** Where an assistant answer came from: "local" (course notes) or "ai". */
  mode?: "local" | "ai" | null;
  created_at: string;
}

export interface AIMode {
  mode: "local" | "ai";
  label: string;
  reason: string;
}

export interface Notification {
  id: string;
  type: string;
  title: string;
  body: string | null;
  is_read: boolean;
  created_at: string;
}

// ── Quizzes ────────────────────────────────────────────────────

export interface QuizListItem {
  id: string;
  title: string;
  description: string | null;
  passing_score: number;
  time_limit_minutes: number | null;
  max_attempts: number | null;
  question_count: number;
  course_title?: string | null;
  course_slug?: string | null;
  kind?: "quiz" | "mock_exam";
  instructions?: string | null;
  /** Per-learner progress, filled by the quiz list for the signed-in student. */
  attempts_used?: number;
  attempts_remaining?: number | null;
  best_score?: number;
  passed?: boolean;
  can_attempt?: boolean;
}

export interface QuizDetail {
  id: string;
  title: string;
  description: string | null;
  passing_score: number;
  time_limit_minutes: number | null;
  max_attempts: number | null;
  attempts_used: number;
  attempts_remaining: number | null;
  best_score: number;
  can_attempt: boolean;
  kind?: "quiz" | "mock_exam";
  instructions?: string | null;
  blueprint?: {
    sections?: { name: string; marks: number; questions?: number }[];
    syllabus?: string[];
  } | null;
  course_title?: string | null;
  course_slug?: string | null;
  /** Set when the learner already has an unexpired attempt in progress. */
  active_attempt_id?: string | null;
  active_attempt_expires_at?: string | null;
  questions: Question[];
}

export interface QuizAttemptStart {
  attempt_id: string;
  started_at: string;
  expires_at: string | null;
  time_limit_seconds: number | null;
  attempts_used: number;
  attempts_remaining: number | null;
  max_attempts: number | null;
  best_score: number;
}

export interface Question {
  id: string;
  question_type: string;
  content: string;
  explanation: string | null;
  points: number;
  options: QuestionOption[];
}

export interface QuestionOption {
  id: string;
  content: string;
  is_correct: boolean;
}

export interface QuizFeedbackItem {
  question_id: string;
  question: string;
  correct: boolean;
  explanation: string | null;
  correct_option_ids: string[];
  selected_option_ids: string[];
  chapter_title?: string | null;
  chapter_href?: string | null;
}

export interface WeakestQuizChapter {
  chapter_title: string;
  correct: number;
  total: number;
  accuracy: number;
  lesson_href: string;
  practice_href: string;
}

export interface QuizResult {
  quiz_id: string;
  attempt_id?: string | null;
  score: number;
  passed: boolean;
  total_points: number;
  earned_points: number;
  /** XP actually granted: only the improvement over the previous best. */
  xp_earned: number;
  correct_answers: number;
  total_questions: number;
  attempt_number: number;
  attempts_remaining: number | null;
  best_score: number;
  duration_seconds: number;
  question_times: Record<string, number>;
  completed_at: string;
  feedback?: QuizFeedbackItem[];
  /** The chapter this attempt went worst in, with where to study it. */
  weakest_chapter?: WeakestQuizChapter | null;
}

export interface SavedSnippet {
  id: string;
  title: string;
  language: string;
  code: string;
  stdin: string | null;
  created_at: string;
  updated_at: string;
}

// ── Projects ───────────────────────────────────────────────────

export interface ProjectDetail {
  id: string;
  course_id: string | null;
  module_id: string | null;
  title: string;
  description: string;
  requirements: string;
  difficulty: string;
  is_capstone: boolean;
  estimated_duration_hours: number | null;
  skill_tags: string[] | null;
  starter_files: Record<string, unknown> | null;
}

export interface ProjectSubmission {
  id: string;
  project_id: string;
  code_files: Record<string, unknown>;
  review_status: string;
  review_feedback: string | null;
  review_score: number | null;
  submitted_at: string;
}

// ── Discussions ────────────────────────────────────────────────

export interface Discussion {
  id: string;
  lesson_id: string | null;
  user_id: string;
  display_name: string;
  title: string;
  content: string;
  is_resolved: boolean;
  vote_count: number;
  reply_count: number;
  created_at: string;
  updated_at: string;
  replies: DiscussionReply[];
}

export interface DiscussionReply {
  id: string;
  discussion_id: string;
  user_id: string;
  display_name: string;
  parent_id: string | null;
  content: string;
  is_solution: boolean;
  vote_count: number;
  created_at: string;
  updated_at: string;
}

// ── Leaderboard ────────────────────────────────────────────────

export interface LeaderboardEntry {
  user_id: string;
  display_name: string;
  avatar_url: string | null;
  xp_earned: number;
  rank: number;
  current_level: number;
}

export interface UserRank {
  rank: number;
  xp_earned: number;
  period_type: string;
}

// ── Reviews & Knowledge ────────────────────────────────────────

export interface Review {
  id: string;
  user_id: string;
  display_name: string;
  rating: number;
  review: string | null;
  created_at: string;
}

export interface KnowledgeItem {
  topic: string;
  slug: string;
  mastery_level: number;
  confidence: number;
  assessment_count: number;
  /** unseen | learning | practicing | solid | mastered */
  level: string;
  /** True when the estimate has faded since the last successful attempt. */
  is_stale: boolean;
}

// ── Mistake notebook ───────────────────────────────────────────

export interface Mistake {
  submission_id: string;
  exercise_id: string;
  exercise_title: string;
  lesson_id: string | null;
  score: number | null;
  attempt_number: number;
  failed_at: string;
  review_stage: number;
  interval_days: number;
  resurface_at: string;
  days_overdue: number;
}

export interface WeakestChapter {
  course_title: string;
  course_slug: string;
  lesson_title: string;
  lesson_slug: string;
  module_title?: string | null;
  chapter_title: string;
  link: string;
  exercise_id: string;
  exercise_title: string;
  practice_href: string;
  attempted_exercises: number;
  passed_exercises: number;
  attempts: number;
  accuracy: number;
}

// ── Classroom / School Life ─────────────────────────────────────

export interface FeedComment {
  id: string;
  author_id: string;
  author_name: string;
  body: string;
  created_at: string;
}

export interface FeedPost {
  id: string;
  course_id: string | null;
  course_title: string | null;
  author_id: string;
  author_name: string;
  title: string | null;
  body: string;
  scope: "course" | "school";
  is_pinned: boolean;
  attachment_url: string | null;
  created_at: string;
  comment_count: number;
  reaction_count: number;
  reacted: boolean;
  comments: FeedComment[];
}

export interface MessageThread {
  id: string;
  title: string | null;
  course_id: string | null;
  is_group: boolean;
  participant_ids: string[];
  participant_names: string[];
  last_message: string | null;
  last_message_at: string | null;
  unread_count: number;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  thread_id: string;
  sender_id: string;
  sender_name: string;
  body: string;
  created_at: string;
}

export interface CalendarEventItem {
  id: string;
  course_id: string | null;
  course_title: string | null;
  created_by: string | null;
  created_by_name: string;
  title: string;
  description: string | null;
  event_type: "class" | "exam" | "assignment" | "holiday" | "event";
  starts_at: string;
  ends_at: string | null;
  location: string | null;
  is_all_day: boolean;
}

export interface AssignmentSubmissionItem {
  id: string;
  user_id: string;
  student_name: string;
  content: string | null;
  attachment_url: string | null;
  status: "submitted" | "graded" | "returned";
  is_late: boolean;
  score: number | null;
  feedback: string | null;
  submitted_at: string;
  graded_at: string | null;
}

export interface AssignmentItem {
  id: string;
  course_id: string;
  course_title: string | null;
  module_id: string | null;
  title: string;
  instructions: string;
  due_at: string;
  max_points: number;
  allow_late: boolean;
  attachment_url: string | null;
  created_at: string;
  is_overdue: boolean;
  submission_count: number;
  my_submission: AssignmentSubmissionItem | null;
  submissions: AssignmentSubmissionItem[];
}

export interface LibraryResourceItem {
  id: string;
  course_id: string | null;
  course_title: string | null;
  created_by: string | null;
  created_by_name: string;
  title: string;
  description: string | null;
  resource_type: "link" | "pdf" | "note" | "video" | "dataset";
  url: string | null;
  content: string | null;
  tags: string[];
  created_at: string;
}

export interface AbsenceItem {
  id: string;
  user_id: string;
  student_name: string;
  course_id: string | null;
  date_from: string;
  date_to: string;
  reason: string;
  status: "pending" | "approved" | "rejected";
  review_note: string | null;
  reviewed_at: string | null;
  created_at: string;
}

export interface PersonItem {
  id: string;
  display_name: string;
  username: string;
  role: string;
  avatar_url: string | null;
}

// ── Study activity (progress heatmap) ──

export interface ActivityDay {
  date: string;
  lessons_completed: number;
  practice_answered: number;
  quiz_attempts: number;
  minutes_studied: number;
  level: number;
  is_today: boolean;
  is_future: boolean;
}

export interface ActivityResponse {
  weeks: number;
  start: string;
  end: string;
  today: string;
  tz_offset_minutes: number;
  days: ActivityDay[];
}

// ── Revision sheets ──

export interface RevisionSheetItem {
  kind: "point" | "formula";
  text: string;
}

export interface RevisionSheetSection {
  heading: string;
  items: RevisionSheetItem[];
}

export interface RevisionSheetSummary {
  id: string;
  course_id: string;
  course_slug: string;
  course_title: string;
  subject: string;
  module_id: string;
  module_slug: string;
  module_title: string;
  module_order: number;
  title: string;
  summary: string;
  tags: string[];
  section_count: number;
  item_count: number;
  headings: string[];
}

export interface RevisionSheetDetail extends RevisionSheetSummary {
  sections: RevisionSheetSection[];
}
