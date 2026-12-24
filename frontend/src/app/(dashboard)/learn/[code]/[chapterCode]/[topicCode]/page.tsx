'use client';

import * as React from 'react';
import Link from 'next/link';
import { ChevronRight, FileText, Play, AlertTriangle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { SafeHtml } from '@/components/ui/safe-html';

interface TopicPageProps {
  params: { code: string; chapterCode: string; topicCode: string };
}

interface LessonBlockMeta {
  examples?: string[];
  formula?: string;
  table?: { headers: string[]; rows: string[][] };
  worked_example?: string[] | string;
  note?: string;
  limitations?: string[];
  answers?: string[];
  [key: string]: unknown;
}

interface LessonBlockView {
  id: string;
  type: string;
  title: string | null;
  content: string;
  order: number;
  metadata: LessonBlockMeta;
}

export default function TopicPage({ params }: TopicPageProps) {
  const subjectCode = params.code;
  const chapterCode = params.chapterCode;
  const topicCode = params.topicCode;
  const [topicName, setTopicName] = React.useState<string>('Lesson');
  const [lesson, setLesson] = React.useState<{
    id: string;
    title: string;
    description: string;
    blocks: LessonBlockView[];
    estimated_minutes: number;
  } | null>(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    async function fetchLesson() {
      try {
        const token = localStorage.getItem('access_token');

        // Fetch subject curriculum to find the topic and lesson
        const subjectResponse = await fetch(`/api/proxy/curriculum/subjects/${subjectCode}`, {
          headers: token ? { Authorization: `Bearer ${token}` } : {},
        });

        if (!subjectResponse.ok) {
          throw new Error('Failed to load curriculum');
        }

        const subjectData = await subjectResponse.json();
        const units = subjectData.units || [];

        let foundTopicName = '';
        let lessonId = '';

        for (const unit of units) {
          const chapters = unit.children || [];
          for (const chapter of chapters) {
            if (chapter.code === chapterCode) {
              const chapterTopics = chapter.children || [];
              for (const topic of chapterTopics) {
                if (topic.code === topicCode) {
                  foundTopicName = topic.name;
                  // Find lesson for this topic
                  const lessonResponse = await fetch(
                    `/api/proxy/lessons/chapter/${chapter.id}`,
                    {
                      headers: token ? { Authorization: `Bearer ${token}` } : {},
                    }
                  );
                  if (lessonResponse.ok) {
                    const lessons = await lessonResponse.json();
                    const topicLesson = lessons.find((l: any) => l.topic_id === topic.id);
                    if (topicLesson) {
                      lessonId = topicLesson.id;
                      setLesson({
                        id: topicLesson.id,
                        title: topicLesson.title,
                        description: topicLesson.description || '',
                        blocks: [],
                        estimated_minutes: topicLesson.estimated_minutes,
                      });
                    }
                  }
                  break;
                }
              }
            }
          }
        }

        setTopicName(foundTopicName || topicCode);

        // Fetch lesson blocks if we found a lesson
        if (lessonId) {
          const blocksResponse = await fetch(`/api/proxy/lessons/${lessonId}`, {
            headers: token ? { Authorization: `Bearer ${token}` } : {},
          });
          if (blocksResponse.ok) {
            const lessonData = await blocksResponse.json();
            setLesson({
              ...lesson!,
              blocks: (lessonData.blocks || []).map((b: any) => ({
                id: b.id,
                type: b.type,
                title: b.title,
                content: b.content,
                order: b.order,
                metadata: b.metadata || {},
              })),
            });
          }
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load lesson');
      } finally {
        setLoading(false);
      }
    }

    fetchLesson();
  }, [subjectCode, chapterCode, topicCode]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px]">
        <div className="animate-spin h-12 w-12 border-4 border-primary border-t-transparent rounded-full mb-4" />
        <p className="text-muted-foreground">Loading lesson...</p>
      </div>
    );
  }

  if (error || !lesson) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] text-center">
        <AlertTriangle className="h-12 w-12 text-muted-foreground mb-3" />
        <h2 className="text-heading-lg">{error || 'Lesson not found'}</h2>
        <Link href={`/learn/${subjectCode}/${chapterCode}`} className="text-primary">
          Back to Topics
        </Link>
      </div>
    );
  }

  const renderBlock = (block: LessonBlockView) => {
    switch (block.type) {
      case 'TEXT':
        return (
          <div key={block.id} className="prose prose-lg text-foreground max-w-none mb-6">
            {block.title && <h3 className="mt-6 mb-2 text-heading-sm font-semibold">{block.title}</h3>}
            {(block.metadata as Record<string, unknown>)?.content_html ? (
              <SafeHtml
                html={String((block.metadata as Record<string, unknown>).content_html)}
                className="text-body-sm"
              />
            ) : (
              <div className="whitespace-pre-wrap text-body-sm">{block.content}</div>
            )}
            {block.metadata.examples && (
              <div className="mt-4 p-4 bg-muted/50 rounded-lg border border-border">
                <h4 className="text-body-sm font-semibold mb-2">Examples</h4>
                <ul className="list-disc list-inside space-y-1 text-body-sm">
                  {block.metadata.examples.map((ex: string, i: number) => (
                    <li key={i}>{ex}</li>
                  ))}
                </ul>
              </div>
            )}
            {block.metadata.formula && (
              <div className="mt-4 p-4 bg-primary/5 rounded-lg border border-primary/20">
                <p className="font-mono text-lg font-semibold text-primary">{block.metadata.formula}</p>
              </div>
            )}
            {block.metadata.table && (
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b">
                      {block.metadata.table.headers.map((h: string) => (
                        <th key={h} className="p-2 text-body-sm font-semibold text-foreground border-b border-border">
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {block.metadata.table.rows.map((row: string[], i: number) => (
                      <tr key={i} className="border-b border-border">
                        {row.map((cell: string, j: number) => (
                          <td key={j} className="p-2 text-body-sm border-b border-border">
                            {cell}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            {block.metadata.worked_example && (
              <div className="mt-4 p-4 bg-amber-50 rounded-lg border border-amber-200">
                <h4 className="text-body-sm font-semibold text-amber-800 mb-2">Worked Example</h4>
                <div className="text-body-sm whitespace-pre-wrap">
                  {Array.isArray(block.metadata.worked_example)
                    ? block.metadata.worked_example.map((ex: string, i: number) => (
                        <div key={i} className="mb-1">• {ex}</div>
                      ))
                    : block.metadata.worked_example}
                </div>
              </div>
            )}
            {block.metadata.note && (
              <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
                <h4 className="text-body-sm font-semibold text-blue-800 mb-2">Note</h4>
                <p className="text-body-sm">{block.metadata.note}</p>
              </div>
            )}
            {block.metadata.limitations && (
              <div className="mt-4 p-4 bg-red-50 rounded-lg border border-red-200">
                <h4 className="text-body-sm font-semibold text-red-800 mb-2">Limitations</h4>
                <ul className="list-disc list-inside text-body-sm space-y-1">
                  {block.metadata.limitations.map((lim: string, i: number) => (
                    <li key={i}>{lim}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        );
      case 'PRACTICE':
        return (
          <div key={block.id} className="mb-6 p-6 bg-amber-50 rounded-lg border border-amber-200">
            {block.title && <h3 className="mt-0 mb-2 text-heading-sm font-semibold text-amber-800">{block.title}</h3>}
            <div className="whitespace-pre-wrap text-body-sm">{block.content}</div>
            {block.metadata.answers && (
              <div className="mt-4 pt-4 border-t border-amber-200">
                <h4 className="text-body-sm font-semibold text-amber-800 mb-2">Answers</h4>
                <ul className="list-disc list-inside text-body-sm space-y-1">
                  {block.metadata.answers.map((ans: string, i: number) => (
                    <li key={i}>{ans}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        );
      case 'SUMMARY':
        return (
          <div key={block.id} className="mb-6 p-6 bg-blue-50 rounded-lg border border-blue-200">
            {block.title && <h3 className="mt-0 mb-2 text-heading-sm font-semibold text-blue-800">{block.title}</h3>}
            <div className="whitespace-pre-wrap text-body-sm">{block.content}</div>
          </div>
        );
      case 'WORKED_EXAMPLE':
        return (
          <div key={block.id} className="mb-6 p-6 bg-green-50 rounded-lg border border-green-200">
            {block.title && <h3 className="mt-0 mb-2 text-heading-sm font-semibold text-green-800">{block.title}</h3>}
            <div className="whitespace-pre-wrap text-body-sm">{block.content}</div>
          </div>
        );
      case 'QUIZ':
        return (
          <div key={block.id} className="mb-6 p-6 bg-purple-50 rounded-lg border border-purple-200">
            {block.title && <h3 className="mt-0 mb-2 text-heading-sm font-semibold text-purple-800">{block.title}</h3>}
            <div className="whitespace-pre-wrap text-body-sm">{block.content}</div>
          </div>
        );
      default:
        return (
          <div key={block.id} className="mb-6">
            {block.title && <h3 className="mb-2 text-heading-sm font-semibold">{block.title}</h3>}
            <div className="whitespace-pre-wrap text-body-sm">{block.content}</div>
          </div>
        );
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <Link href={`/learn/${subjectCode}/${chapterCode}`} className="text-body-sm text-muted-foreground flex items-center gap-1">
          <ChevronRight className="h-4 w-4 rotate-180" /> Back to Topics
        </Link>
        <div className="flex items-center gap-2">
          <Badge variant="outline">Lesson</Badge>
          <Badge variant="outline" className="text-body-xs">CBSE Class XI</Badge>
        </div>
      </div>

      <Card>
        <CardHeader className="p-6 pb-3">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <div>
              <h1 className="text-display-lg font-semibold text-foreground">
                Lesson: {topicName}
              </h1>
              <p className="text-body-md text-muted-foreground mt-1">
                {lesson.description || `Learn about ${topicName}`}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <Progress
                value={lesson.blocks.length > 0 ? 50 : 0}
                className="w-48"
              />
              <span className="text-body-sm font-medium">
                {lesson.estimated_minutes} min read
              </span>
            </div>
          </div>
        </CardHeader>

        <CardContent className="p-6 pt-0">
          {lesson.blocks.length === 0 ? (
            <div className="text-center py-12">
              <FileText className="h-12 w-12 text-muted-foreground mx-auto mb-3 opacity-50" />
              <p className="text-body-md text-muted-foreground">No lesson content available yet</p>
            </div>
          ) : (
            <div className="space-y-6">
              {lesson.blocks.map(renderBlock)}
            </div>
          )}

          <div className="mt-8 flex items-center justify-between pt-6 border-t border-border">
            <Link href="/practice" className="text-primary hover:underline">
              <span className="flex items-center gap-1">
                <FileText className="h-4 w-4" /> Practice Questions
              </span>
            </Link>
            <Button>
              <Link href="/practice" className="flex items-center gap-2">
                Start Practice <Play className="h-4 w-4" />
              </Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
