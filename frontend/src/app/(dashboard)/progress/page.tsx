'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import { BarChart3, TrendingUp, Clock, Target } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { progressApi } from '@/lib/api';

export default function ProgressPage() {
  const [dashboard, setDashboard] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      const data = await progressApi.dashboard();
      setDashboard(data);
    } catch (e) {
      console.error('Failed to load progress', e);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 space-y-6">
      <h1 className="text-display-lg font-semibold text-foreground">Academic Progress</h1>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="p-4 pb-2">
            <CardTitle className="text-heading-md">Overall Mastery</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold">{dashboard?.overview.overall_mastery || 0}%</div>
                <p className="text-body-sm text-muted-foreground">of topics mastered</p>
              </div>
              <Progress value={dashboard?.overview.overall_mastery || 0} className="w-32" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="p-4 pb-2">
            <CardTitle className="text-heading-md">Study Streak</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <div className="text-2xl font-bold">{dashboard?.overview.study_streak_days || 0}</div>
            <p className="text-body-sm text-muted-foreground">days</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="p-4 pb-2">
            <CardTitle className="text-heading-md">Time Spent</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <div className="text-2xl font-bold">{dashboard?.overview.total_time_hours || 0}h</div>
            <p className="text-body-sm text-muted-foreground">total study time</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="p-4 pb-2">
            <CardTitle className="text-heading-md">Unresolved Mistakes</CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <div className="text-2xl font-bold text-destructive">{dashboard?.stats.unresolved_mistakes_count || 0}</div>
            <p className="text-body-sm text-muted-foreground">to review</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="p-4 pb-2">
            <CardTitle className="text-heading-md flex items-center gap-2">
              <BarChart3 className="h-4 w-4" /> Subject Progress
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <div className="space-y-4">
              {dashboard?.subject_progress?.map((s: any) => (
                <div key={s.subject_code} className="p-3 rounded-lg border border-border">
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-medium text-body-sm">{s.subject_name}</h4>
                    <Badge variant="outline">{s.mastery_level}</Badge>
                  </div>
                  <Progress value={s.mastery_score || 0} className="w-full h-2 mb-1" />
                  <div className="flex justify-between text-body-xs text-muted-foreground">
                    <span>{s.topics_attempted}/{s.total_topics} topics</span>
                    <span>{s.mastery_score?.toFixed(0)}%</span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="p-4 pb-2">
            <CardTitle className="text-heading-md flex items-center gap-2">
              <TrendingUp className="h-4 w-4" /> Recent Examinations
            </CardTitle>
          </CardHeader>
          <CardContent className="p-4 pt-0">
            <div className="space-y-4">
              {dashboard?.recent_examinations?.map((e: any, i: number) => (
                <div key={i} className="p-3 rounded-lg border border-border">
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-medium text-body-sm">Examination #{i + 1}</h4>
                    <span className="text-body-xs">{e.percentage?.toFixed(0)}%</span>
                  </div>
                  <div className="flex items-center gap-2 mb-2">
                    <Progress value={e.percentage || 0} className="w-24 h-2" />
                  </div>
                  <div className="flex gap-2 text-body-xs text-muted-foreground">
                    <span>{e.correct_count}/{e.total_questions} correct</span>
                    <span>{new Date(e.evaluated_at).toLocaleDateString()}</span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
