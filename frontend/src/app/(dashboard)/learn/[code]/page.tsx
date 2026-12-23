'use client';

import * as React from 'react';
import Link from 'next/link';
import { ChevronRight, AlertTriangle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';

const SUBJECT_META: Record<string, { name: string; code: string; color: string }> = {
  ACCOUNTANCY: { name: 'Accountancy', code: '055', color: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400' },
  BUSINESS_STUDIES: { name: 'Business Studies', code: '054', color: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' },
  ECONOMICS: { name: 'Economics', code: '030', color: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400' },
  ENGLISH_CORE: { name: 'English Core', code: '301', color: 'bg-violet-100 text-violet-700 dark:bg-violet-900/30 dark:text-violet-400' },
  COMPUTER_SCIENCE: { name: 'Computer Science', code: '083', color: 'bg-cyan-100 text-cyan-700 dark:bg-cyan-900/30 dark:text-cyan-400' },
};

const FALLBACK_CHAPTERS: Record<string, Array<{ code: string; name: string; topics: number; marks?: number }>> = {
  ACCOUNTANCY: [
    { code: 'CH_1', name: 'Introduction to Accounting', topics: 4, marks: 12 },
    { code: 'CH_2', name: 'Theory Base of Accounting', topics: 4, marks: 12 },
    { code: 'CH_3', name: 'Recording of Business Transactions', topics: 4, marks: 44 },
    { code: 'CH_4', name: 'Bank Reconciliation Statement', topics: 3, marks: 44 },
    { code: 'CH_5', name: 'Depreciation, Provisions & Reserves', topics: 3, marks: 44 },
    { code: 'CH_7', name: 'Financial Statements', topics: 4, marks: 24 },
    { code: 'CH_8', name: 'Accounts from Incomplete Records', topics: 3, marks: 24 },
    { code: 'CH_9', name: 'Computerised Accounting (Project)', topics: 3, marks: 20 },
  ],
  BUSINESS_STUDIES: [
    { code: 'CH_1', name: 'Nature and Purpose of Business', topics: 4 },
    { code: 'CH_2', name: 'Forms of Business Organisations', topics: 5 },
    { code: 'CH_3', name: 'Private, Public and Global Enterprises', topics: 3 },
    { code: 'CH_4', name: 'Business Services', topics: 4 },
    { code: 'CH_5', name: 'Emerging Modes of Business', topics: 2 },
    { code: 'CH_6', name: 'Social Responsibility & Ethics', topics: 2 },
  ],
  ECONOMICS: [
    { code: 'CH_1', name: 'Introduction to Economics', topics: 2 },
    { code: 'CH_2', name: 'Consumer Equilibrium and Demand', topics: 3 },
    { code: 'CH_3', name: 'Producer Behaviour and Supply', topics: 4 },
    { code: 'CH_4', name: 'Forms of Market and Price Determination', topics: 3 },
  ],
  ENGLISH_CORE: [
    { code: 'CH_1', name: 'Reading Comprehension', topics: 2 },
    { code: 'CH_2', name: 'Creative Writing Skills', topics: 4 },
    { code: 'CH_3', name: 'Hornbill Prose', topics: 3 },
    { code: 'CH_4', name: 'Hornbill Poetry', topics: 3 },
    { code: 'CH_5', name: 'Snapshots Prose', topics: 3 },
  ],
  COMPUTER_SCIENCE: [
    { code: 'CH_1', name: 'Computer System', topics: 2 },
    { code: 'CH_2', name: 'Data Representation', topics: 2 },
    { code: 'CH_3', name: 'Boolean Algebra', topics: 2 },
    { code: 'CH_4', name: 'Introduction to Python', topics: 3 },
    { code: 'CH_5', name: 'Control Flow', topics: 2 },
    { code: 'CH_6', name: 'Data Management', topics: 2 },
    { code: 'CH_7', name: 'Society, Law and Ethics', topics: 2 },
  ],
};

interface ChapterNode {
  id: string;
  code: string;
  name: string;
  order: number;
  children: any[];
}

interface SubjectPageProps {
  params: { code: string };
}

export default function SubjectPage({ params }: SubjectPageProps) {
  const subjectCode = params.code;
  const subject = SUBJECT_META[subjectCode];
  const [chapters, setChapters] = React.useState<Array<{ code: string; name: string; topics: number; marks?: number }>>([]);
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    async function fetchChapters() {
      if (!subject) {
        setLoading(false);
        return;
      }
      try {
        const token = localStorage.getItem('access_token');
        const response = await fetch(`/api/proxy/curriculum/subjects/${subjectCode}`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (response.ok) {
          const data = await response.json();
          const unitNodes: ChapterNode[] = data.units || [];
          const allChapters = unitNodes.flatMap((unit) =>
            (unit.children || []).map((ch: ChapterNode) => ({
              code: ch.code,
              name: ch.name,
              topics: (ch.children || []).length,
            }))
          );
          setChapters(allChapters);
        } else {
          setChapters(FALLBACK_CHAPTERS[subjectCode] || []);
        }
      } catch {
        setChapters(FALLBACK_CHAPTERS[subjectCode] || []);
      } finally {
        setLoading(false);
      }
    }
    fetchChapters();
  }, [subjectCode, subject]);

  if (!subject) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px]">
        <AlertTriangle className="h-12 w-12 text-muted-foreground mb-3" />
        <h2 className="text-heading-lg">Subject not found</h2>
        <Link href="/learn" className="text-primary">Back to subjects</Link>
      </div>
    );
  }

  const displayChapters = chapters.length > 0 ? chapters : FALLBACK_CHAPTERS[subjectCode] || [];

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <Link href="/learn" className="text-body-sm text-muted-foreground flex items-center gap-1">
          <ChevronRight className="h-4 w-4 rotate-180" /> Back to Subjects
        </Link>
        <div className="flex items-center gap-2">
          <Badge className={subject.color}>{subject.code}</Badge>
          <span className="text-body-md text-muted-foreground">Class 11 CBSE</span>
        </div>
      </div>

      <div className="flex flex-col">
        <h1 className="text-display-lg font-semibold text-foreground">{subject.name}</h1>
        <p className="text-body-md text-muted-foreground mt-1">
          Select a chapter to view topics, lessons, and practice questions
        </p>
      </div>

      {loading && (
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-1/3 bg-muted rounded" />
          <div className="h-8 w-2/3 bg-muted rounded" />
          <div className="h-8 w-1/2 bg-muted rounded" />
        </div>
      )}

      {!loading && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {displayChapters.map((chapter) => (
            <Card key={chapter.code} className="hover:border-primary transition-colors">
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md">{chapter.name}</CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="flex items-center justify-between text-body-sm text-muted-foreground mb-3">
                  <span>{chapter.topics} topics</span>
                  {chapter.marks && <span>{chapter.marks} marks</span>}
                </div>
                <Link
                  href={`/learn/${subjectCode}/${chapter.code}`}
                  className="flex items-center justify-between w-full"
                >
                  <span className="text-primary">Open chapter</span>
                  <ChevronRight className="h-4 w-4" />
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
