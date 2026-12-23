'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ChevronRight, BookOpen, Play, FileText } from 'lucide-react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';

interface ChapterPageProps {
  params: { code: string; chapterCode: string };
}

const CHAPTER_TOPICS: Record<string, Array<{ code: string; name: string; hasLesson: boolean }>> = {
  CH_1: [
    { code: 'T_1_1', name: 'Meaning and Objectives of Accounting', hasLesson: true },
    { code: 'T_1_2', name: 'Accounting Information Users', hasLesson: true },
    { code: 'T_1_3', name: 'Basic Accounting Terms', hasLesson: true },
    { code: 'T_1_4', name: 'Accounting Equation', hasLesson: true },
  ],
  CH_2: [
    { code: 'T_2_1', name: 'GAAP', hasLesson: true },
    { code: 'T_2_2', name: 'Accounting Standards', hasLesson: true },
    { code: 'T_2_3', name: 'Bases of Accounting', hasLesson: true },
    { code: 'T_2_4', name: 'Accounting Concepts and Conventions', hasLesson: true },
  ],
};

export default function ChapterPage({ params }: ChapterPageProps) {
  const subjectCode = params.code;
  const chapterCode = params.chapterCode;
  const topics = CHAPTER_TOPICS[chapterCode] || [];

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <Link href={`/learn/${subjectCode}`} className="text-body-sm text-muted-foreground flex items-center gap-1">
          <ChevronRight className="h-4 w-4 rotate-180" /> Back to Chapters
        </Link>
        <h1 className="text-display-lg font-semibold text-foreground">Chapter Topics</h1>
      </div>

      <div className="space-y-3">
        {topics.length > 0 ? (
          <div className="grid gap-3 sm:grid-cols-2">
            {topics.map((topic) => (
              <Card key={topic.code} className="hover:border-primary transition-colors cursor-pointer group">
                <CardHeader className="p-4 pb-2 flex flex-row items-center justify-between">
                  <div>
                    <CardTitle className="text-heading-sm">{topic.name}</CardTitle>
                    <Badge variant="outline" className="text-body-xs mt-1">
                      {topic.hasLesson ? 'Lesson Available' : 'Coming Soon'}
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
            <p className="text-body-md text-muted-foreground">No topics available for this chapter</p>
          </div>
        )}
      </div>
    </div>
  );
}
