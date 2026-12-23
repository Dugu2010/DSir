'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import { FileText } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { examinationApi } from '@/lib/api';

interface ExaminationsPageProps {
  searchParams?: { [key: string]: string | string[] | undefined };
}

export default function ExaminationsPage({ searchParams }: ExaminationsPageProps) {
  const [exams, setExams] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadExams();
  }, []);

  const loadExams = async () => {
    try {
      const data = await examinationApi.list();
      setExams(Array.isArray(data) ? data : []);
    } catch (e) {
      console.error('Failed to load examinations', e);
    } finally {
      setLoading(false);
    }
  };

  const createExam = async () => {
    const title = prompt('Enter examination title:');
    if (!title) return;
    const date = prompt('Enter exam date (YYYY-MM-DD):');
    if (!date) return;

    try {
      await examinationApi.create({
        type: 'FULL_MOCK',
        title,
        subject_codes: ['ACCOUNTANCY', 'BUSINESS_STUDIES', 'ECONOMICS', 'ENGLISH_CORE', 'COMPUTER_SCIENCE'],
        duration_minutes: 180,
        max_marks: 100,
        settings: { total_questions: 40 },
      });
      loadExams();
    } catch (e) {
      console.error('Failed to create examination', e);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Examinations</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Take timed mock tests and chapter-wise examinations
          </p>
        </div>
        <Button onClick={createExam}>
          <a href="#" className="flex items-center gap-2">
            <span className="underline">Create New Examination</span>
          </a>
        </Button>
      </div>

      {loading && (
        <div className="flex justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {!loading && exams.length === 0 && (
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <FileText className="h-12 w-12 text-muted-foreground mb-3 opacity-50" />
          <h2 className="text-heading-lg">No examinations yet</h2>
          <p className="text-body-md text-muted-foreground">Create your first mock examination to start practicing</p>
        </div>
      )}

      {!loading && exams.length > 0 && (
        <div className="space-y-3">
          {exams.map((e) => (
            <Card key={e.id} className="hover:border-primary transition-colors">
              <CardHeader className="p-4 pb-2 flex flex-row items-center justify-between">
                <div>
                  <CardTitle className="text-heading-md">{e.title}</CardTitle>
                  <p className="text-body-sm text-muted-foreground">
                    {e.type} &bull; {e.duration_minutes} minutes &bull; Max {e.max_marks} marks
                  </p>
                </div>
                <Badge variant={e.status === 'COMPLETED' ? 'secondary' : 'outline'}>
                  {e.status.replace('_', ' ')}
                </Badge>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="flex items-center justify-between">
                  <span className="text-body-sm text-muted-foreground">
                    {new Date(e.scheduled_at || e.created_at).toLocaleDateString()}
                  </span>
                  <Button size="sm" asChild>
                    <a href={`/examinations/${e.id}`}>View Details</a>
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
