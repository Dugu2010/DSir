'use client';

import * as React from 'react';
import { formatRelativeTime, formatDuration, cn } from '@/lib/utils';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';
import {
  Calendar,
  Clock,
  Target,
  AlertTriangle,
  TrendingUp,
  BookOpen,
  FileText,
  RotateCcw,
  Brain,
  Zap,
  ChevronRight,
  CheckCircle2,
  Circle,
  AlertCircle,
} from 'lucide-react';
import Link from 'next/link';

interface PlanItem {
  id: string;
  type: string;
  title: string;
  subject_code?: string;
  chapter_id?: string;
  topic_id?: string;
  estimated_minutes: number;
  priority: number;
  status: string;
  source: string;
  source_id?: string;
  action_url?: string;
}

interface TodayData {
  greeting: string;
  date: string;
  plan: PlanItem[];
  upcoming_exams: Array<{
    id: string;
    title: string;
    type: string;
    subject_code?: string;
    start_at: string;
    all_day: boolean;
  }>;
  due_revision_count: number;
  overdue_revision_count: number;
  weak_topics: Array<{
    topic_id: string;
    topic_name: string;
    subject_code: string;
    mastery_level: string;
    mistake_count: number;
    last_attempt_at: string;
  }>;
  continue_learning?: {
    type: string;
    id: string;
    title: string;
    subject_code: string;
    progress_percentage: number;
    last_accessed_at: string;
  };
  quick_stats: {
    study_streak_days: number;
    total_study_minutes_today: number;
    total_study_minutes_week: number;
    mastery_progress: number;
    questions_solved_today: number;
    questions_solved_week: number;
  };
}

const typeIcons: Record<string, React.ComponentType<{ className?: string }>> = {
  LEARN: BookOpen,
  PRACTICE: Target,
  REVISE: RotateCcw,
  TEST: FileText,
  MOCK_EXAM: FileText,
  MISTAKE_REVIEW: AlertTriangle,
  BUFFER: Clock,
};

const typeColors: Record<string, string> = {
  LEARN: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
  PRACTICE: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400',
  REVISE: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
  TEST: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
  MOCK_EXAM: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
  MISTAKE_REVIEW: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
  BUFFER: 'bg-gray-100 text-gray-700 dark:bg-gray-800 dark:text-gray-400',
};

const statusIcons = {
  PENDING: Circle,
  IN_PROGRESS: AlertCircle,
  COMPLETED: CheckCircle2,
  SKIPPED: Circle,
  OVERDUE: AlertCircle,
};

export default function TodayPage() {
  const [todayData, setTodayData] = React.useState<TodayData | null>(null);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    async function fetchTodayData() {
      try {
        const response = await fetch('/api/learners/me/dashboard');
        if (response.ok) {
          const data = await response.json();
          setTodayData(data);
        }
      } catch (error) {
        console.error('Failed to fetch today data:', error);
      } finally {
        setLoading(false);
      }
    }
    fetchTodayData();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-8 w-1/4 bg-muted rounded" />
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-24 bg-muted rounded-xl" />
          ))}
        </div>
        <div className="h-64 bg-muted rounded-xl" />
      </div>
    );
  }

  if (!todayData) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">Unable to load dashboard</p>
      </div>
    );
  }

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
  };

  const subjectColors: Record<string, string> = {
    ACCOUNTANCY: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
    BUSINESS_STUDIES: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
    ECONOMICS: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
    ENGLISH_CORE: 'bg-violet-100 text-violet-700 dark:bg-violet-900/30 dark:text-violet-400',
    COMPUTER_SCIENCE: 'bg-cyan-100 text-cyan-700 dark:bg-cyan-900/30 dark:text-cyan-400',
  };

  return (
    <div className="space-y-6 max-w-[1400px]">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-sm font-semibold text-foreground">{getGreeting()}. Here&apos;s your plan for today.</h1>
          <p className="text-body-sm text-muted-foreground mt-1">
            {new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' })}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm">
            <a href="/planner" className="flex items-center gap-2">
              <span className="underline">View Full Planner</span>
            </a>
          </Button>
          <Button size="sm">
            <a href="/practice" className="flex items-center gap-2">
              <span className="underline">Start Practice</span>
            </a>
          </Button>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          icon={TrendingUp}
          label="Mastery Progress"
          value={`${todayData.quick_stats.mastery_progress.toFixed(1)}%`}
          trend="+2.3% this week"
        />
        <StatCard
          icon={Zap}
          label="Today&apos;s Study"
          value={formatDuration(todayData.quick_stats.total_study_minutes_today)}
          trend={`${todayData.quick_stats.questions_solved_today} questions solved`}
        />
        <StatCard
          icon={Brain}
          label="Weekly Progress"
          value={formatDuration(todayData.quick_stats.total_study_minutes_week)}
          trend={`${todayData.quick_stats.questions_solved_week} questions this week`}
        />
        <StatCard
          icon={Target}
          label="Study Streak"
          value={`${todayData.quick_stats.study_streak_days} days`}
          trend="Keep it going!"
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_380px]">
        <div className="space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between p-4 pb-2">
              <CardTitle className="text-heading-md">Today&apos;s Study Plan</CardTitle>
              <Badge variant="outline">{todayData.plan.length} activities</Badge>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="max-h-[500px]">
                <ul className="divide-y divide-border" role="list">
                  {todayData.plan.length === 0 ? (
                    <li className="p-8 text-center text-muted-foreground">
                      <Calendar className="h-12 w-12 mx-auto mb-3 opacity-50" />
                      <p className="text-body-md">No activities scheduled for today</p>
                      <p className="text-body-sm mt-1">Add items from the Planner or let AI suggest a plan</p>
                    </li>
                  ) : (
                    todayData.plan.map((item) => {
                      const Icon = typeIcons[item.type] || Target;
                      const StatusIcon = statusIcons[item.status as keyof typeof statusIcons] || Circle;
                      return (
                        <li
                          key={item.id}
                          className={cn(
                            'flex items-center gap-4 p-4 hover:bg-muted/50 transition-colors',
                            item.status === 'COMPLETED' && 'opacity-60'
                          )}
                        >
                          <div className={cn('flex h-10 w-10 items-center justify-center rounded-lg shrink-0', typeColors[item.type])}>
                            <Icon className="h-5 w-5" aria-hidden="true" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              <h4 className="font-medium text-body-md truncate">{item.title}</h4>
                              {item.subject_code && (
                                <Badge variant="outline" className={subjectColors[item.subject_code] || 'badge-outline'}>
                                  {item.subject_code.replace('_', ' ')}
                                </Badge>
                              )}
                            </div>
                            <div className="flex items-center gap-3 mt-1 text-body-sm text-muted-foreground">
                              <span className="flex items-center gap-1">
                                <Clock className="h-3.5 w-3.5" />
                                {formatDuration(item.estimated_minutes)}
                              </span>
                              <span className="flex items-center gap-1">
                                <StatusIcon className="h-3.5 w-3.5" />
                                {item.status.replace('_', ' ')}
                              </span>
                              {item.action_url && (
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  asChild
                                  className="ml-auto h-8 px-2 text-body-xs"
                                >
                                  <Link href={item.action_url}>Start</Link>
                                </Button>
                              )}
                            </div>
                          </div>
                          <ChevronRight className="h-5 w-5 text-muted-foreground shrink-0" />
                        </li>
                      );
                    })
                  )}
                </ul>
              </ScrollArea>
            </CardContent>
          </Card>

          {todayData.continue_learning && (
            <Card className="border-primary/30">
              <CardHeader className="p-4 pb-2">
                <div className="flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
                    <BookOpen className="h-4 w-4 text-primary" />
                  </div>
                  <div>
                    <p className="text-caption text-muted-foreground">Continue Learning</p>
                    <h3 className="font-medium text-body-md">{todayData.continue_learning.title}</h3>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <Badge className={subjectColors[todayData.continue_learning.subject_code] || 'badge-outline'}>
                      {todayData.continue_learning.subject_code.replace('_', ' ')}
                    </Badge>
                    <div className="hidden sm:block w-32">
                      <div className="h-2 bg-muted rounded-full overflow-hidden">
                        <div
                          className="h-full bg-primary rounded-full transition-all"
                          style={{ width: `${todayData.continue_learning.progress_percentage}%` }}
                        />
                      </div>
                    </div>
                    <span className="text-body-sm text-muted-foreground">
                      {todayData.continue_learning.progress_percentage}%
                    </span>
                  </div>
                  <Button size="sm">
                    <a href={`/learn/${todayData.continue_learning.id}`} className="flex items-center gap-2">
                      <span className="underline">Continue</span>
                    </a>
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {todayData.weak_topics.length > 0 && (
            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md flex items-center gap-2">
                  <AlertTriangle className="h-5 w-5 text-warning" />
                  Weak Topics Needing Attention
                </CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <ul className="divide-y divide-border" role="list">
                  {todayData.weak_topics.slice(0, 5).map((topic) => (
                    <li key={topic.topic_id} className="p-4 hover:bg-muted/50">
                      <div className="flex items-start justify-between gap-4">
                        <div className="flex-1 min-w-0">
                          <h4 className="font-medium text-body-md">{topic.topic_name}</h4>
                          <div className="flex items-center gap-2 mt-1">
                            <Badge className={subjectColors[topic.subject_code] || 'badge-outline'}>
                              {topic.subject_code.replace('_', ' ')}
                            </Badge>
                            <Badge variant="outline">{topic.mastery_level.replace('_', ' ')}</Badge>
                            <span className="text-body-sm text-muted-foreground">
                              {topic.mistake_count} mistakes
                            </span>
                          </div>
                        </div>
                        <Button variant="ghost" size="sm" asChild>
                          <Link href={`/practice?topic=${topic.topic_id}`}>Practice</Link>
                        </Button>
                      </div>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader className="p-4 pb-2">
              <CardTitle className="text-heading-md flex items-center gap-2">
                <FileText className="h-5 w-5" />
                Upcoming Examinations
              </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
              <ul className="divide-y divide-border" role="list">
                {todayData.upcoming_exams.length === 0 ? (
                  <li className="p-8 text-center text-muted-foreground">
                    <FileText className="h-12 w-12 mx-auto mb-3 opacity-50" />
                    <p className="text-body-md">No upcoming examinations</p>
                    <p className="text-body-sm mt-1">Schedule examinations in the Planner</p>
                  </li>
                ) : (
                  todayData.upcoming_exams.map((exam) => (
                    <li key={exam.id} className="p-4 hover:bg-muted/50">
                      <div className="flex items-start justify-between gap-3">
                        <div className="flex-1 min-w-0">
                          <h4 className="font-medium text-body-md">{exam.title}</h4>
                          <div className="flex items-center gap-2 mt-1 text-body-sm text-muted-foreground">
                            <span className="flex items-center gap-1">
                              <Calendar className="h-3.5 w-3.5" />
                              {formatRelativeTime(exam.start_at)}
                            </span>
                            {exam.subject_code && (
                              <Badge className={subjectColors[exam.subject_code] || 'badge-outline ml-2'}>
                                {exam.subject_code.replace('_', ' ')}
                              </Badge>
                            )}
                          </div>
                        </div>
                        <Button variant="ghost" size="icon">
                          <a href={`/examinations/${exam.id}`} className="flex items-center gap-2">
                            <ChevronRight className="h-4 w-4" />
                          </a>
                        </Button>
                      </div>
                    </li>
                  ))
                )}
              </ul>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="p-4 pb-2">
              <CardTitle className="text-heading-md flex items-center gap-2">
                <RotateCcw className="h-5 w-5" />
                Revision Status
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4 p-4 pt-0">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-body-md">Due Today</p>
                  <p className="text-caption text-muted-foreground">Ready for review</p>
                </div>
                <div className="text-right">
                  <p className="text-2xl font-bold text-foreground">{todayData.due_revision_count}</p>
                  <p className="text-caption text-muted-foreground">cards</p>
                </div>
              </div>
              <Separator />
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-body-md text-warning">Overdue</p>
                  <p className="text-caption text-muted-foreground">Should review soon</p>
                </div>
                <div className="text-right">
                  <p className="text-2xl font-bold text-warning">{todayData.overdue_revision_count}</p>
                  <p className="text-caption text-muted-foreground">cards</p>
                </div>
              </div>
              <Separator />
              <Button variant="outline" className="w-full">
                <a href="/revision" className="flex items-center justify-center">
                  <span className="underline">Start Revision Session</span>
                </a>
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="p-4 pb-2">
              <CardTitle className="text-heading-md flex items-center gap-2">
                <AlertTriangle className="h-5 w-5 text-destructive" />
                Unresolved Mistakes
              </CardTitle>
            </CardHeader>
            <CardContent className="p-4 pt-0">
              <Button variant="outline" className="w-full">
                <a href="/mistakes" className="flex items-center justify-center">
                  <span className="underline">Review Mistake Notebook</span>
                </a>
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}

function StatCard({
  icon: Icon,
  label,
  value,
  trend,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string;
  trend: string;
}) {
  return (
    <Card>
      <CardContent className="p-5">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-body-sm text-muted-foreground">{label}</p>
            <p className="text-display-sm font-semibold text-foreground mt-1">{value}</p>
            <p className="text-body-xs text-muted-foreground mt-1">{trend}</p>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-muted">
            <Icon className="h-6 w-6 text-muted-foreground" />
          </div>
        </div>
      </CardContent>
    </Card>
  );
}