'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import { Calendar, Plus, Clock, Target, RefreshCw } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';

export default function PlannerPage() {
  const [examTitle, setExamTitle] = useState('');
  const [examDate, setExamDate] = useState('');
  const [dailyHours, setDailyHours] = useState(3);
  const [subjects, setSubjects] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [planResult, setPlanResult] = useState<any>(null);

  const allSubjects = ['ACCOUNTANCY', 'BUSINESS_STUDIES', 'ECONOMICS', 'ENGLISH_CORE', 'COMPUTER_SCIENCE'];

  const toggleSubject = (code: string) => {
    setSubjects(subjects.includes(code) ? subjects.filter((s) => s !== code) : [...subjects, code]);
  };

  const generatePlan = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/v1/planner/plans/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          examination_title: examTitle,
          examination_date: examDate,
          daily_study_hours: dailyHours,
          subject_codes: subjects,
        }),
      });
      const data = await res.json();
      setPlanResult(data);
    } catch (e) {
      console.error('Failed to generate plan', e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Study Planner</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Generate an intelligent exam preparation plan
          </p>
        </div>
      </div>

      <Card>
        <CardHeader className="p-6 pb-3">
          <CardTitle className="text-heading-md">Create Preparation Plan</CardTitle>
        </CardHeader>
        <CardContent className="p-6 pt-0">
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div className="flex flex-col gap-2">
              <label className="text-body-sm text-muted-foreground">Examination Title</label>
              <Input value={examTitle} onChange={(e) => setExamTitle(e.target.value)} placeholder="e.g., Annual Exam 2026" />
            </div>
            <div className="flex flex-col gap-2">
              <label className="text-body-sm text-muted-foreground">Exam Date</label>
              <Input type="date" value={examDate} onChange={(e) => setExamDate(e.target.value)} />
            </div>
            <div className="flex flex-col gap-2">
              <label className="text-body-sm text-muted-foreground">Daily Study Hours</label>
              <Input type="number" value={dailyHours} onChange={(e) => setDailyHours(parseFloat(e.target.value) || 3)} min="1" max="12" />
            </div>
          </div>

          <div className="mt-4">
            <label className="text-body-sm text-muted-foreground block mb-2">Subjects to Cover</label>
            <div className="grid gap-2 sm:grid-cols-3">
              {allSubjects.map((s) => (
                <Button
                  key={s}
                  variant={subjects.includes(s) ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => toggleSubject(s)}
                  className="text-left justify-start w-full"
                >
                  {s.replace('_', ' ')}
                </Button>
              ))}
            </div>
          </div>

          <Button onClick={generatePlan} disabled={loading || !examTitle || !examDate || subjects.length === 0} className="w-full mt-4">
            {loading ? 'Generating Plan...' : 'Generate Intelligent Plan'}
          </Button>
        </CardContent>
      </Card>

      {planResult && (
        <Card>
          <CardHeader className="p-6 pb-3">
            <CardTitle className="text-heading-md flex items-center gap-2">
              <RefreshCw className="h-5 w-5" /> Plan Generated
            </CardTitle>
          </CardHeader>
          <CardContent className="p-6 pt-0">
            <div className="grid gap-4 sm:grid-cols-3">
              <Card className="p-4">
                <CardTitle className="text-body-sm text-muted-foreground">Total Days</CardTitle>
                <div className="text-2xl font-bold">{planResult.total_days}</div>
              </Card>
              <Card className="p-4">
                <CardTitle className="text-body-sm text-muted-foreground">Study Sessions</CardTitle>
                <div className="text-2xl font-bold">{planResult.total_sessions}</div>
              </Card>
              <Card className="p-4">
                <CardTitle className="text-body-sm text-muted-foreground">Subjects</CardTitle>
                <div className="text-2xl font-bold">{planResult.subjects_covered.length}</div>
              </Card>
            </div>
            <p className="mt-4 text-body-sm text-muted-foreground">
              Your plan has been created. View it in the Timetable or start with today's sessions.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
