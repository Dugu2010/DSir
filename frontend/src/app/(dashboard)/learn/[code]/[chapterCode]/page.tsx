'use client';

import * as React from 'react';
import Link from 'next/link';
import { ChevronRight, Play, FileText, AlertTriangle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';

interface TopicNode {
  id: string;
  code: string;
  name: string;
  order: number;
}

interface ChapterPageProps {
  params: { code: string; chapterCode: string };
}

const FALLBACK_TOPICS: Record<string, Array<{ code: string; name: string }>> = {
  CH_1: [
    { code: 'T_1_1', name: 'Meaning and Objectives of Accounting' },
    { code: 'T_1_2', name: 'Accounting Information Users' },
    { code: 'T_1_3', name: 'Basic Accounting Terms' },
    { code: 'T_1_4', name: 'Accounting Equation' },
  ],
  CH_2: [
    { code: 'T_2_1', name: 'GAAP' },
    { code: 'T_2_2', name: 'Accounting Standards' },
    { code: 'T_2_3', name: 'Bases of Accounting' },
    { code: 'T_2_4', name: 'Accounting Concepts and Conventions' },
  ],
  CH_3: [
    { code: 'T_3_1', name: 'Vouchers and Source Documents' },
    { code: 'T_3_2', name: 'Journal Entries' },
    { code: 'T_3_3', name: 'Ledger Posting' },
    { code: 'T_3_4', name: 'Trial Balance' },
  ],
  CH_4: [
    { code: 'T_4_1', name: 'Meaning and Need' },
    { code: 'T_4_2', name: 'Preparation of BRS' },
    { code: 'T_4_3', name: 'Adjusted Cash Book' },
  ],
  CH_5: [
    { code: 'T_5_1', name: 'Concept of Depreciation' },
    { code: 'T_5_2', name: 'Methods of Depreciation (SLM, WDV)' },
    { code: 'T_5_3', name: 'Provisions and Reserves' },
  ],
  CH_7: [
    { code: 'T_7_1', name: 'Trading and Profit & Loss Account' },
    { code: 'T_7_2', name: 'Balance Sheet' },
    { code: 'T_7_3', name: 'Adjustments in Financial Statements' },
    { code: 'T_7_4', name: 'Preparation with Adjustments' },
  ],
  CH_8: [
    { code: 'T_8_1', name: 'Single Entry System' },
    { code: 'T_8_2', name: 'Ascertainment of Profit' },
  ],
  CH_9: [
    { code: 'T_9_1', name: 'Introduction to CAS' },
    { code: 'T_9_2', name: 'Accounting Software' },
    { code: 'T_9_3', name: 'Database Concepts' },
  ],
};

export default function ChapterPage({ params }: ChapterPageProps) {
  const subjectCode = params.code;
  const chapterCode = params.chapterCode;
  const [topics, setTopics] = React.useState<Array<{ code: string; name: string }>>([]);
  const [chapterName, setChapterName] = React.useState<string>('Chapter Topics');
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    async function fetchTopics() {
      try {
        const token = localStorage.getItem('access_token');
        const response = await fetch(`/api/proxy/curriculum/subjects/${subjectCode}`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });
        if (response.ok) {
          const data = await response.json();
          const units = data.units || [];
          for (const unit of units) {
            const chapters = unit.children || [];
            for (const chapter of chapters) {
              if (chapter.code === chapterCode) {
                setChapterName(chapter.name);
                const topicList = (chapter.children || []).map((t: TopicNode) => ({
                  code: t.code,
                  name: t.name,
                }));
                setTopics(topicList);
                setLoading(false);
                return;
              }
            }
          }
        }
        setTopics(FALLBACK_TOPICS[chapterCode] || []);
        setLoading(false);
      } catch {
        setTopics(FALLBACK_TOPICS[chapterCode] || []);
        setLoading(false);
      }
    }
    fetchTopics();
  }, [subjectCode, chapterCode]);

  const displayTopics = topics.length > 0 ? topics : FALLBACK_TOPICS[chapterCode] || [];

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <Link href={`/learn/${subjectCode}`} className="text-body-sm text-muted-foreground flex items-center gap-1">
          <ChevronRight className="h-4 w-4 rotate-180" /> Back to Chapters
        </Link>
        <h1 className="text-display-lg font-semibold text-foreground">{chapterName}</h1>
      </div>

      {loading && (
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-1/3 bg-muted rounded" />
          <div className="h-8 w-2/3 bg-muted rounded" />
        </div>
      )}

      {!loading && (
        <div className="space-y-3">
          {displayTopics.length > 0 ? (
            <div className="grid gap-3 sm:grid-cols-2">
              {displayTopics.map((topic) => (
                <Card key={topic.code} className="hover:border-primary transition-colors cursor-pointer group">
                  <CardHeader className="p-4 pb-2 flex flex-row items-center justify-between">
                    <div>
                      <CardTitle className="text-heading-sm">{topic.name}</CardTitle>
                      <Badge variant="outline" className="text-body-xs mt-1">
                        Lesson Available
                      </Badge>
                    </div>
                    <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-muted/50">
                      <Play className="h-4 w-4" aria-hidden="true" />
                    </div>
                  </CardHeader>
                  <CardContent className="p-4 pt-0">
                    <Link
                      href={`/learn/${subjectCode}/${chapterCode}/${topic.code}`}
                      className="block h-full"
                    >
                      <span className="text-body-sm text-muted-foreground">
                        Open lesson <FileText className="h-3.5 w-3.5 ml-1 opacity-50" />
                      </span>
                    </Link>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-3 opacity-50" />
              <AlertTriangle className="h-6 w-6 text-muted-foreground mt-3" />
              <p className="text-body-md text-muted-foreground">No topics available for this chapter</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
