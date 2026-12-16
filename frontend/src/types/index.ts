export type EducationBoard = 'CBSE' | 'ICAI' | 'STATE' | 'OTHER';
export type AcademicSession = `${number}-${number}`;

export type SubjectCode =
  | 'ACCOUNTANCY'
  | 'BUSINESS_STUDIES'
  | 'ECONOMICS'
  | 'ENGLISH_CORE'
  | 'COMPUTER_SCIENCE'
  | 'MATHEMATICS'
  | 'HINDI_CORE'
  | 'CA_ACCOUNTING'
  | 'CA_BUSINESS_LAWS'
  | 'CA_QUANTITATIVE_APTITUDE'
  | 'CA_BUSINESS_ECONOMICS';

export type SubjectName =
  | 'Accountancy'
  | 'Business Studies'
  | 'Economics'
  | 'English Core'
  | 'Computer Science'
  | 'Mathematics'
  | 'Hindi Core'
  | 'CA Accounting'
  | 'CA Business Laws'
  | 'CA Quantitative Aptitude'
  | 'CA Business Economics';

export interface Subject {
  code: SubjectCode;
  name: SubjectName;
  board: EducationBoard;
  classLevel: 11 | 12 | 'FOUNDATION';
  isCore: boolean;
  order: number;
  icon: string;
  color: string;
}

export const SUBJECTS: Subject[] = [
  { code: 'ACCOUNTANCY', name: 'Accountancy', board: 'CBSE', classLevel: 11, isCore: true, order: 1, icon: 'calculator', color: 'hsl(155 45% 24%)' },
  { code: 'BUSINESS_STUDIES', name: 'Business Studies', board: 'CBSE', classLevel: 11, isCore: true, order: 2, icon: 'briefcase', color: 'hsl(220 60% 35%)' },
  { code: 'ECONOMICS', name: 'Economics', board: 'CBSE', classLevel: 11, isCore: true, order: 3, icon: 'trending-up', color: 'hsl(36 55% 48%)' },
  { code: 'ENGLISH_CORE', name: 'English Core', board: 'CBSE', classLevel: 11, isCore: true, order: 4, icon: 'book-open', color: 'hsl(280 50% 40%)' },
  { code: 'COMPUTER_SCIENCE', name: 'Computer Science', board: 'CBSE', classLevel: 11, isCore: false, order: 5, icon: 'code', color: 'hsl(180 50% 35%)' },
  { code: 'MATHEMATICS', name: 'Mathematics', board: 'CBSE', classLevel: 11, isCore: false, order: 6, icon: 'function-square', color: 'hsl(330 55% 45%)' },
];

export type CurriculumNodeType = 'SUBJECT' | 'UNIT' | 'CHAPTER' | 'TOPIC' | 'SKILL';

export interface CurriculumNode {
  id: string;
  type: CurriculumNodeType;
  code: string;
  name: string;
  description?: string;
  parentId?: string;
  children: CurriculumNode[];
  order: number;
  estimatedHours?: number;
  prerequisites?: string[];
  learningObjectives?: string[];
  tags?: string[];
  sourceRef?: SourceReference;
  isOptional?: boolean;
}

export interface SourceReference {
  document: string;
  chapter?: string;
  page?: string;
  section?: string;
  url?: string;
  verified: boolean;
  verifiedAt?: string;
  verifiedBy?: string;
}

export type MasteryLevel =
  | 'NOT_STARTED'
  | 'LEARNING'
  | 'PRACTISING'
  | 'DEVELOPING'
  | 'PROFICIENT'
  | 'MASTERED'
  | 'NEEDS_REVISION';

export interface MasteryRecord {
  id: string;
  learnerId: string;
  nodeId: string;
  nodeType: CurriculumNodeType;
  level: MasteryLevel;
  score: number;
  evidenceCount: number;
  lastAssessedAt: string;
  nextReviewAt?: string;
  streak: number;
  updatedAt: string;
}

export type QuestionType =
  | 'MCQ'
  | 'MULTI_SELECT'
  | 'ASSERTION_REASON'
  | 'CASE_BASED'
  | 'SHORT_ANSWER'
  | 'LONG_ANSWER'
  | 'NUMERICAL'
  | 'FILL_BLANK'
  | 'MATCHING'
  | 'ORDERING'
  | 'DIAGRAM_LABEL'
  | 'GRAPH_INTERPRETATION'
  | 'JOURNAL_ENTRY'
  | 'LEDGER_POSTING'
  | 'FINANCIAL_STATEMENT'
  | 'CODE_OUTPUT'
  | 'CODE_DEBUG'
  | 'CODE_WRITE'
  | 'SQL_QUERY';

export type DifficultyLevel = 'FOUNDATIONAL' | 'BASIC' | 'INTERMEDIATE' | 'ADVANCED' | 'EXPERT';

export interface Question {
  id: string;
  version: number;
  type: QuestionType;
  subjectCode: SubjectCode;
  chapterId: string;
  topicId?: string;
  skillIds?: string[];
  difficulty: DifficultyLevel;
  marks: number;
  estimatedMinutes: number;
  stem: string;
  stemHtml?: string;
  options?: QuestionOption[];
  correctAnswer: QuestionAnswer;
  answerSpecification?: AnswerSpecification;
  rubric?: EvaluationRubric;
  explanation?: string;
  explanationHtml?: string;
  hints?: string[];
  tags?: string[];
  sourceRef?: SourceReference;
  isVerified: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface QuestionOption {
  id: string;
  text: string;
  textHtml?: string;
  isCorrect: boolean;
  feedback?: string;
}

export interface QuestionAnswer {
  value: unknown;
  format: 'text' | 'number' | 'object' | 'array' | 'code' | 'journal' | 'ledger';
}

export interface AnswerSpecification {
  type: QuestionType;
  expectedValue: unknown;
  tolerance?: number;
  unit?: string;
  acceptEquivalent?: boolean;
  partialCreditRules?: PartialCreditRule[];
  journalSchema?: JournalEntrySchema;
  ledgerSchema?: LedgerSchema;
  codeSpec?: CodeSpecification;
}

export interface PartialCreditRule {
  condition: string;
  marks: number;
  description: string;
}

export interface JournalEntrySchema {
  requiredAccounts: string[];
  debitAccounts: string[];
  creditAccounts: string[];
  amounts?: Record<string, number>;
  narrationRequired?: boolean;
}

export interface LedgerSchema {
  accounts: LedgerAccountSpec[];
  openingBalances?: Record<string, number>;
}

export interface LedgerAccountSpec {
  name: string;
  type: 'ASSET' | 'LIABILITY' | 'EQUITY' | 'REVENUE' | 'EXPENSE';
  side: 'DEBIT' | 'CREDIT';
}

export interface CodeSpecification {
  language: string;
  expectedOutput?: string;
  testCases?: CodeTestCase[];
  constraints?: string[];
}

export interface CodeTestCase {
  input: string;
  expectedOutput: string;
  description?: string;
}

export interface EvaluationRubric {
  version: number;
  criteria: RubricCriterion[];
  totalMarks: number;
  passThreshold?: number;
}

export interface RubricCriterion {
  id: string;
  name: string;
  description: string;
  marks: number;
  weight: number;
  levels: RubricLevel[];
}

export interface RubricLevel {
  score: number;
  label: string;
  description: string;
  indicators: string[];
}

export type AttemptStatus = 'IN_PROGRESS' | 'SUBMITTED' | 'EVALUATING' | 'EVALUATED' | 'REVIEWED';

export interface Attempt {
  id: string;
  learnerId: string;
  questionId: string;
  questionVersion: number;
  status: AttemptStatus;
  response: QuestionResponse;
  score?: number;
  maxScore: number;
  evaluation?: EvaluationResult;
  timeSpentSeconds: number;
  startedAt: string;
  submittedAt?: string;
  evaluatedAt?: string;
  hintsUsed: number;
  attemptNumber: number;
}

export interface QuestionResponse {
  value: unknown;
  format: QuestionAnswer['format'];
  working?: string;
  workings?: Record<string, unknown>;
}

export interface EvaluationResult {
  score: number;
  maxScore: number;
  percentage: number;
  criteriaScores?: Record<string, number>;
  feedback: string;
  feedbackHtml?: string;
  detailedFeedback?: DetailedFeedback[];
  isProvisional: boolean;
  evaluatedBy: 'SYSTEM' | 'AI' | 'HUMAN' | 'HYBRID';
  evaluatedAt: string;
}

export interface DetailedFeedback {
  criterionId: string;
  criterionName: string;
  score: number;
  maxScore: number;
  feedback: string;
  strengths: string[];
  improvements: string[];
}

export type MistakeCategory =
  | 'CONCEPTUAL'
  | 'MISREMEMBERED'
  | 'WRONG_FORMULA'
  | 'CALCULATION_ERROR'
  | 'WRONG_ACCOUNTING_TREATMENT'
  | 'WRONG_ANSWER_STRUCTURE'
  | 'MISINTERPRETED_QUESTION'
  | 'CARELESS'
  | 'TIME_MANAGEMENT';

export interface MistakeRecord {
  id: string;
  learnerId: string;
  attemptId: string;
  questionId: string;
  questionVersion: number;
  category: MistakeCategory;
  categoryConfidence: number;
  categorySource: 'AI' | 'LEARNER' | 'SYSTEM';
  learnerCategory?: MistakeCategory;
  originalQuestion: Question;
  learnerResponse: QuestionResponse;
  correctResponse: QuestionAnswer;
  explanation: string;
  explanationHtml?: string;
  topicId: string;
  subtopicId?: string;
  repeatedCount: number;
  previousAttemptIds: string[];
  nextReviewAt: string;
  isResolved: boolean;
  resolvedAt?: string;
  resolutionNote?: string;
  createdAt: string;
  updatedAt: string;
}

export type RevisionCardType =
  | 'FLASHCARD'
  | 'RECALL'
  | 'EXPLAIN'
  | 'SOLVE'
  | 'RECONSTRUCT'
  | 'PREDICT'
  | 'CODE_TRACE';

export interface RevisionCard {
  id: string;
  learnerId: string;
  questionId?: string;
  topicId: string;
  type: RevisionCardType;
  front: string;
  frontHtml?: string;
  back: string;
  backHtml?: string;
  difficulty: DifficultyLevel;
  fsrsState: FSRSState;
  createdAt: string;
  updatedAt: string;
}

export interface FSRSState {
  due: string;
  stability: number;
  difficulty: number;
  elapsedDays: number;
  scheduledDays: number;
  reps: number;
  lapses: number;
  state: 0 | 1 | 2 | 3;
  lastReview?: string;
}

export interface ReviewEvent {
  id: string;
  cardId: string;
  learnerId: string;
  rating: 1 | 2 | 3 | 4;
  reviewedAt: string;
  timeTakenSeconds: number;
  previousState: FSRSState;
  newState: FSRSState;
}

export type ExaminationType =
  | 'TOPIC_TEST'
  | 'CHAPTER_TEST'
  | 'MULTI_CHAPTER_TEST'
  | 'SUBJECT_TEST'
  | 'WEEKLY_TEST'
  | 'MONTHLY_EXAM'
  | 'FULL_MOCK'
  | 'CUSTOM';

export interface Examination {
  id: string;
  learnerId: string;
  type: ExaminationType;
  title: string;
  description?: string;
  subjectCodes: SubjectCode[];
  chapterIds?: string[];
  topicIds?: string[];
  durationMinutes: number;
  maxMarks: number;
  questionDistribution: QuestionDistribution[];
  difficultyDistribution: DifficultyDistribution[];
  status: 'DRAFT' | 'SCHEDULED' | 'IN_PROGRESS' | 'COMPLETED' | 'ABANDONED';
  scheduledAt?: string;
  startedAt?: string;
  completedAt?: string;
  timeRemainingSeconds?: number;
  currentQuestionIndex: number;
  questions: ExaminationQuestion[];
  settings: ExaminationSettings;
  createdAt: string;
  updatedAt: string;
}

export interface QuestionDistribution {
  chapterId: string;
  questionCount: number;
  marks: number;
}

export interface DifficultyDistribution {
  difficulty: DifficultyLevel;
  percentage: number;
}

export interface ExaminationQuestion {
  id: string;
  questionId: string;
  questionVersion: number;
  order: number;
  marks: number;
  isAnswered: boolean;
  isMarkedForReview: boolean;
  response?: QuestionResponse;
  timeSpentSeconds: number;
}

export interface ExaminationSettings {
  allowNavigation: boolean;
  showMarks: boolean;
  showTimer: boolean;
  allowReview: boolean;
  randomizeQuestions: boolean;
  randomizeOptions: boolean;
  pauseAllowed: boolean;
  maxPauses: number;
  autoSubmit: boolean;
  passingMarks?: number;
}

export interface ExaminationResult {
  id: string;
  examinationId: string;
  learnerId: string;
  score: number;
  maxScore: number;
  percentage: number;
  subjectScores: SubjectScore[];
  chapterScores: ChapterScore[];
  topicScores: TopicScore[];
  timeTakenSeconds: number;
  questionsAttempted: number;
  questionsCorrect: number;
  questionsIncorrect: number;
  questionsUnattempted: number;
  markedForReview: number;
  difficultyBreakdown: DifficultyBreakdown[];
  mistakeRecords: string[];
  strengths: string[];
  weaknesses: string[];
  recommendations: string[];
  completedAt: string;
}

export interface SubjectScore {
  subjectCode: SubjectCode;
  score: number;
  maxScore: number;
  percentage: number;
}

export interface ChapterScore {
  chapterId: string;
  score: number;
  maxScore: number;
  percentage: number;
}

export interface TopicScore {
  topicId: string;
  score: number;
  maxScore: number;
  percentage: number;
}

export interface DifficultyBreakdown {
  difficulty: DifficultyLevel;
  attempted: number;
  correct: number;
  accuracy: number;
}

export type PlanItemType =
  | 'LEARN'
  | 'PRACTICE'
  | 'REVISE'
  | 'TEST'
  | 'MOCK_EXAM'
  | 'MISTAKE_REVIEW'
  | 'BUFFER';

export interface StudyPlan {
  id: string;
  learnerId: string;
  title: string;
  description?: string;
  targetExaminationId?: string;
  startDate: string;
  endDate: string;
  status: 'ACTIVE' | 'COMPLETED' | 'PAUSED' | 'ARCHIVED';
  items: PlanItem[];
  createdAt: string;
  updatedAt: string;
}

export interface PlanItem {
  id: string;
  planId: string;
  type: PlanItemType;
  title: string;
  description?: string;
  subjectCode?: SubjectCode;
  chapterId?: string;
  topicId?: string;
  scheduledDate: string;
  scheduledStartTime?: string;
  estimatedMinutes: number;
  actualMinutes?: number;
  status: 'PENDING' | 'IN_PROGRESS' | 'COMPLETED' | 'SKIPPED' | 'OVERDUE';
  priority: number;
  dependsOn?: string[];
  metadata?: Record<string, unknown>;
  completedAt?: string;
}

export interface CalendarEvent {
  id: string;
  learnerId: string;
  title: string;
  description?: string;
  type: 'EXAMINATION' | 'TEST' | 'ASSIGNMENT' | 'PROJECT' | 'PRACTICAL' | 'STUDY_SESSION' | 'PERSONAL' | 'HOLIDAY';
  subjectCode?: SubjectCode;
  chapterId?: string;
  startAt: string;
  endAt: string;
  allDay: boolean;
  recurrence?: RecurrenceRule;
  color?: string;
  isExternal: boolean;
  externalId?: string;
  metadata?: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

export interface RecurrenceRule {
  frequency: 'DAILY' | 'WEEKLY' | 'MONTHLY' | 'YEARLY';
  interval: number;
  daysOfWeek?: number[];
  dayOfMonth?: number;
  monthOfYear?: number;
  count?: number;
  until?: string;
}

export interface LearnerProfile {
  id: string;
  userId: string;
  name: string;
  email: string;
  avatarUrl?: string;
  board: EducationBoard;
  currentClass: 11 | 12 | 'FOUNDATION';
  academicSession: AcademicSession;
  stream: 'COMMERCE' | 'SCIENCE' | 'ARTS' | 'CA_FOUNDATION';
  subjects: SubjectCode[];
  targetExaminations: TargetExamination[];
  preferences: LearnerPreferences;
  onboardingCompleted: boolean;
  onboardingCompletedAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface TargetExamination {
  id: string;
  name: string;
  type: 'BOARD' | 'SCHOOL' | 'CA_FOUNDATION' | 'OTHER';
  subjectCodes: SubjectCode[];
  date: string;
  isPrimary: boolean;
}

export interface LearnerPreferences {
  theme: 'light' | 'dark' | 'system';
  language: 'en' | 'hi' | 'hinglish';
  dailyStudyGoalMinutes: number;
  preferredStudyHours: { start: string; end: string };
  notifications: NotificationPreferences;
  aiTutor: AITutorPreferences;
  accessibility: AccessibilityPreferences;
}

export interface NotificationPreferences {
  enabled: boolean;
  studyReminders: boolean;
  revisionDue: boolean;
  examApproaching: boolean;
  planUpdates: boolean;
  achievements: boolean;
  email: boolean;
  push: boolean;
}

export interface AITutorPreferences {
  personality: 'formal' | 'friendly' | 'encouraging' | 'direct';
  explanationDepth: 'concise' | 'standard' | 'detailed';
  hintStyle: 'minimal' | 'progressive' | 'guided';
  language: 'en' | 'hi' | 'hinglish';
  autoSuggestHints: boolean;
  showConfidence: boolean;
}

export interface AccessibilityPreferences {
  reducedMotion: boolean;
  highContrast: boolean;
  largeText: boolean;
  screenReaderOptimized: boolean;
  keyboardNavigation: boolean;
}

export interface AIConversation {
  id: string;
  learnerId: string;
  mode: AITutorMode;
  context: AIContext;
  title: string;
  messages: AIMessage[];
  createdAt: string;
  updatedAt: string;
}

export type AITutorMode =
  | 'TEACH'
  | 'ASK'
  | 'HINT'
  | 'PRACTICE'
  | 'EVALUATE'
  | 'REVISION'
  | 'EXAM_MENTOR';

export interface AIContext {
  subjectCode?: SubjectCode;
  chapterId?: string;
  topicId?: string;
  lessonId?: string;
  questionId?: string;
  examinationId?: string;
  currentPlanItemId?: string;
  learnerMastery?: Record<string, MasteryLevel>;
  recentMistakes?: MistakeRecord[];
}

export interface AIMessage {
  id: string;
  conversationId: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  contentHtml?: string;
  mode?: AITutorMode;
  metadata?: AIMessageMetadata;
  createdAt: string;
}

export interface AIMessageMetadata {
  tokensUsed?: number;
  model?: string;
  provider?: string;
  latencyMs?: number;
  confidence?: number;
  sources?: SourceReference[];
  suggestedActions?: AISuggestedAction[];
  relatedQuestions?: string[];
  relatedTopics?: string[];
}

export interface AISuggestedAction {
  type: 'OPEN_LESSON' | 'START_PRACTICE' | 'TAKE_TEST' | 'REVISE_TOPIC' | 'VIEW_MISTAKE' | 'UPDATE_PLAN';
  label: string;
  payload: Record<string, unknown>;
}

export interface ResourceDocument {
  id: string;
  learnerId: string;
  title: string;
  description?: string;
  fileName: string;
  fileSize: number;
  mimeType: string;
  fileUrl: string;
  thumbnailUrl?: string;
  status: 'UPLOADING' | 'PROCESSING' | 'PROCESSED' | 'FAILED' | 'ARCHIVED';
  extractedText?: string;
  structure?: DocumentStructure;
  curriculumMapping?: CurriculumMapping[];
  generatedContentIds?: string[];
  sourceType: 'PDF' | 'IMAGE' | 'DOCX' | 'PPTX' | 'TXT' | 'URL' | 'OTHER';
  tags?: string[];
  createdAt: string;
  updatedAt: string;
}

export interface DocumentStructure {
  chapters: DocumentChapter[];
  totalPages: number;
  language: string;
}

export interface DocumentChapter {
  id: string;
  title: string;
  level: number;
  pageStart: number;
  pageEnd: number;
  sections: DocumentSection[];
}

export interface DocumentSection {
  id: string;
  title: string;
  level: number;
  pageStart: number;
  pageEnd: number;
  concepts: string[];
}

export interface CurriculumMapping {
  documentNodeId: string;
  curriculumNodeId: string;
  confidence: number;
  mappingType: 'EXACT' | 'PARTIAL' | 'RELATED';
}

export interface TodayPlanItem {
  id: string;
  type: PlanItemType;
  title: string;
  subjectCode?: SubjectCode;
  chapterId?: string;
  topicId?: string;
  estimatedMinutes: number;
  priority: number;
  status: 'PENDING' | 'IN_PROGRESS' | 'COMPLETED' | 'SKIPPED';
  source: 'PLAN' | 'REVISION' | 'MISTAKE' | 'EXAM_PREP' | 'AI_SUGGESTION';
  sourceId?: string;
  actionUrl?: string;
}

export interface TodayData {
  greeting: string;
  date: string;
  plan: TodayPlanItem[];
  upcomingExams: TargetExamination[];
  dueRevisionCount: number;
  overdueRevisionCount: number;
  weakTopics: WeakTopic[];
  continueLearning?: ContinueLearning;
  quickStats: QuickStats;
}

export interface WeakTopic {
  topicId: string;
  topicName: string;
  subjectCode: SubjectCode;
  masteryLevel: MasteryLevel;
  mistakeCount: number;
  lastAttemptAt: string;
}

export interface ContinueLearning {
  type: 'LESSON' | 'PRACTICE' | 'EXAMINATION' | 'REVISION';
  id: string;
  title: string;
  subjectCode: SubjectCode;
  progressPercentage: number;
  lastAccessedAt: string;
}

export interface QuickStats {
  studyStreakDays: number;
  totalStudyMinutesToday: number;
  totalStudyMinutesWeek: number;
  masteryProgress: number;
  questionsSolvedToday: number;
  questionsSolvedWeek: number;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: ApiError;
  meta?: ResponseMeta;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
  statusCode: number;
}

export interface ResponseMeta {
  page?: number;
  limit?: number;
  total?: number;
  totalPages?: number;
  timestamp: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  page: number;
  limit: number;
  total: number;
  totalPages: number;
  hasNext: boolean;
  hasPrev: boolean;
}