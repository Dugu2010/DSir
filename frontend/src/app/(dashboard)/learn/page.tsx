'use client';

import * as React from 'react';
import Link from 'next/link';
import { BookOpen, Briefcase, TrendingUp, Book, Code } from 'lucide-react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';

const SUBJECT_ICONS: Record<string, React.ComponentType<{ className?: string }>> = {
  ACCOUNTANCY: BookOpen,
  BUSINESS_STUDIES: Briefcase,
  ECONOMICS: TrendingUp,
  ENGLISH_CORE: Book,
  COMPUTER_SCIENCE: Code,
};

const SUBJECT_COLORS: Record<string, string> = {
  ACCOUNTANCY: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400 border-emerald-200',
  BUSINESS_STUDIES: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400 border-blue-200',
  ECONOMICS: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400 border-amber-200',
  ENGLISH_CORE: 'bg-violet-100 text-violet-700 dark:bg-violet-900/30 dark:text-violet-400 border-violet-200',
  COMPUTER_SCIENCE: 'bg-cyan-100 text-cyan-700 dark:bg-cyan-900/30 dark:text-cyan-400 border-cyan-200',
};

const SUBJECT_META: Record<string, { name: string; code: string; description: string; totalMarks: number; theoryMarks: number; projectMarks?: number; practicalMarks?: number }> = {
  ACCOUNTANCY: { name: 'Accountancy', code: '055', description: 'Financial statements, journal entries, and accounting process', totalMarks: 100, theoryMarks: 80, projectMarks: 20 },
  BUSINESS_STUDIES: { name: 'Business Studies', code: '054', description: 'Business organisation, services, and social responsibility', totalMarks: 100, theoryMarks: 80, projectMarks: 20 },
  ECONOMICS: { name: 'Economics', code: '030', description: 'Statistics and introductory microeconomics', totalMarks: 100, theoryMarks: 80, projectMarks: 20 },
  ENGLISH_CORE: { name: 'English Core', code: '301', description: 'Reading, writing, and literature (Hornbill & Snapshots)', totalMarks: 100, theoryMarks: 80, projectMarks: 20 },
  COMPUTER_SCIENCE: { name: 'Computer Science', code: '083', description: 'Python, computer systems, data management, and ethics', totalMarks: 100, theoryMarks: 70, practicalMarks: 30 },
};

interface SubjectFromApi {
  id: string;
  code: string;
  name: string;
  description: string;
  icon: string;
  color: string;
  order: number;
  total_chapters: number;
  total_topics: number;
  completed_chapters: number;
  mastery_level: string;
  mastery_score: number;
}

export default function LearnPage() {
  const [subjects, setSubjects] = React.useState<SubjectFromApi[]>([]);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    async function fetchSubjects() {
      try {
        const token = localStorage.getItem('access_token');
        const response = await fetch('/api/proxy/curriculum/subjects', {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (response.ok) {
          const data = await response.json();
          setSubjects(data);
        }
      } catch {
        // fall back to empty, will show hardcoded below
      } finally {
        setLoading(false);
      }
    }
    fetchSubjects();
  }, []);

  const displaySubjects = subjects.length > 0 ? subjects : Object.entries(SUBJECT_META).map(([code, meta]) => ({
    code,
    name: meta.name,
    description: meta.description,
    color: SUBJECT_COLORS[code] || '',
    total_chapters: 0,
    total_topics: 0,
    mastery_level: 'NOT_STARTED',
    mastery_score: 0,
  }));

  return (
    <div className="space-y-6 max-w-6xl mx-auto px-4 py-8">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Choose a Subject</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Class 11 CBSE — Select a subject to view chapters and lessons
          </p>
        </div>
        <Button size="sm" variant="outline">
          <a href="/dashboard" className="flex items-center gap-2">
            <span className="underline">Back to Dashboard</span>
          </a>
        </Button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {displaySubjects.map((subject) => {
          const Icon = SUBJECT_ICONS[subject.code] || BookOpen;
          const meta = SUBJECT_META[subject.code];
          return (
            <Link
              key={subject.code}
              href={`/learn/${subject.code}`}
              className="group block"
            >
              <Card className="h-full hover:border-primary transition-colors cursor-pointer">
                <CardHeader className="flex flex-row items-center justify-between p-4 pb-2">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg {subject.color || SUBJECT_COLORS[subject.code] || ''}">
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <Badge variant="outline" className="text-body-xs">
                    {meta ? meta.code : '000'}
                  </Badge>
                </CardHeader>
                <CardContent className="p-4 pt-0">
                  <CardTitle className="text-heading-md">{subject.name}</CardTitle>
                  <CardDescription className="mt-2 text-body-sm text-muted-foreground">
                    {subject.description}
                  </CardDescription>
                </CardContent>
                <CardFooter className="pt-0 pb-4 px-4">
                  <div className="flex items-center justify-between text-caption text-muted-foreground">
                    <span>{subject.total_chapters} chapters</span>
                    <span>{subject.total_topics} topics</span>
                  </div>
                </CardFooter>
              </Card>
            </Link>
          );
        })}
      </div>

      <div className="bg-muted/50 rounded-xl p-6 mt-8">
        <h3 className="font-medium text-body-md mb-3">About CBSE Class XI Commerce</h3>
        <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2">
          <li>All five subjects follow the official CBSE 2026-27 curriculum.</li>
          <li>Accountancy (055), Business Studies (054), Economics (030), English Core (301), Computer Science (083).</li>
          <li>Each subject includes chapter-wise lessons, practice questions, and mock examinations.</li>
          <li>Track your mastery progress and revise weak topics with spaced repetition.</li>
        </ul>
      </div>
    </div>
  );
}
