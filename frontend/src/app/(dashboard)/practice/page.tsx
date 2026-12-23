'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import { Target, Filter, Play, RefreshCw } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { practiceApi } from '@/lib/api';

export default function PracticePage() {
  const [questions, setQuestions] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [subject, setSubject] = useState('');
  const [count, setCount] = useState(10);

  const startPractice = async () => {
    setLoading(true);
    try {
      const res = await practiceApi.session({
        subject_code: subject || undefined,
        question_count: count,
      });
      setQuestions(Array.isArray(res) ? res : []);
    } catch (e) {
      console.error('Failed to start practice', e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Practice Questions</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Test your knowledge with chapter-wise practice
          </p>
        </div>
      </div>

      <Card>
        <CardHeader className="p-6 pb-3">
          <CardTitle className="text-heading-md">Practice Session</CardTitle>
        </CardHeader>
        <CardContent className="p-6 pt-0">
          <div className="grid gap-4 sm:grid-cols-2 items-end">
            <div className="flex flex-col gap-2">
              <label className="text-body-sm text-muted-foreground">Subject</label>
              <Select value={subject} onValueChange={setSubject}>
                <SelectTrigger className="w-48">
                  <SelectValue placeholder="Select subject" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ACCOUNTANCY">Accountancy</SelectItem>
                  <SelectItem value="BUSINESS_STUDIES">Business Studies</SelectItem>
                  <SelectItem value="ECONOMICS">Economics</SelectItem>
                  <SelectItem value="ENGLISH_CORE">English Core</SelectItem>
                  <SelectItem value="COMPUTER_SCIENCE">Computer Science</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex flex-col gap-2">
              <label className="text-body-sm text-muted-foreground">Number of Questions</label>
              <Input type="number" value={count} onChange={(e) => setCount(parseInt(e.target.value) || 10)} min="5" max="50" />
            </div>
            <Button onClick={startPractice} disabled={loading} className="w-full">
              {loading ? 'Loading...' : 'Start Practice Session'}
            </Button>
          </div>
        </CardContent>
      </Card>

      {questions.length > 0 && (
        <Card>
          <CardHeader className="p-6 pb-3">
            <CardTitle className="text-heading-md flex items-center gap-2">
              <Target className="h-5 w-5" /> {questions.length} Questions
            </CardTitle>
          </CardHeader>
          <CardContent className="p-6 pt-0">
            <div className="space-y-4">
              {questions.map((q, i) => (
                <Card key={q.id} className="border-border p-4">
                  <div className="flex justify-between items-start mb-3">
                    <span className="text-body-xs font-medium text-muted-foreground">Q{i + 1}</span>
                    <Badge variant="outline">{q.type}</Badge>
                  </div>
                  <p className="text-body-md mb-3">{q.stem}</p>
                  {q.options && q.options.length > 0 && (
                    <div className="space-y-2">
                      {q.options.map((opt: any) => (
                        <Button key={opt.id} variant="outline" size="sm" className="w-full text-left p-3">
                          {opt.id}. {opt.text}
                        </Button>
                      ))}
                    </div>
                  )}
                  {!q.options && (
                    <div className="bg-muted/50 rounded-lg p-4">
                      <label className="text-body-sm text-muted-foreground block mb-2">Your Answer:</label>
                      <Input placeholder="Type your answer here..." />
                    </div>
                  )}
                </Card>
              ))}
            </div>
            <Button className="w-full">Submit All Answers</Button>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
