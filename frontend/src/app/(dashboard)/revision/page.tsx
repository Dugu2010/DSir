'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import { RotateCcw, AlertTriangle, Play } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { progressApi } from '@/lib/api';

export default function RevisionPage() {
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
      console.error('Failed to load revision dashboard', e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Revision Center</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Spaced repetition and weak-topic review
          </p>
        </div>
      </div>

      {loading && (
        <div className="flex justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {!loading && dashboard && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md">Due Today</CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="text-2xl font-bold">{dashboard.overview.overall_mastery}%</div>
                <p className="text-body-sm text-muted-foreground">Overall Mastery</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md">Total Cards</CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="text-2xl font-bold">{dashboard.stats.total_cards || 0}</div>
                <p className="text-body-sm text-muted-foreground">Revision cards</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md">Weak Topics</CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="text-2xl font-bold">{dashboard.weak_topics.length}</div>
                <p className="text-body-sm text-muted-foreground">Needing attention</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md">Study Streak</CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="text-2xl font-bold">{dashboard.overview.study_streak_days}</div>
                <p className="text-body-sm text-muted-foreground">Days</p>
              </CardContent>
            </Card>
          </div>

          <div className="grid gap-6 lg:grid-cols-3">
            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md flex items-center gap-2">
                  <Play className="h-4 w-4" /> Start Revision Session
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <p className="text-body-sm text-muted-foreground mb-4">
                  Review cards that are due for spaced repetition practice.
                </p>
                <Button className="w-full">
                  <a href="/practice?include_mistakes=true" className="flex items-center justify-center">
                    Start Review
                  </a>
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4" /> Weak Topics
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="space-y-3">
                  {dashboard.weak_topics.slice(0, 5).map((t: any) => (
                    <div key={t.topic_id} className="p-3 rounded-lg bg-muted/50">
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-medium text-body-sm">{t.topic_name}</h4>
                        <Badge variant="outline" className="text-body-xs">{t.level}</Badge>
                      </div>
                      <div className="flex items-center gap-2">
                        <Progress value={t.mastery_score || 0} className="w-32 h-2" />
                        <span className="text-body-xs">{t.mastery_score?.toFixed(0)}%</span>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="p-4 pb-2">
                <CardTitle className="text-heading-md flex items-center gap-2">
                  <RotateCcw className="h-4 w-4" /> Recommendations
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <ul className="space-y-3 text-body-sm">
                  {dashboard.weak_topic_recommendations?.slice(0, 5).map((r: any, i: number) => (
                    <li key={i} className="p-3 rounded-lg border border-border">
                      <p className="font-medium text-body-sm">{r.topic_name}</p>
                      <p className="text-body-xs text-muted-foreground">{r.suggestion}</p>
                      <Badge variant={r.priority === 'high' ? 'destructive' : 'secondary'} className="text-body-xs mt-1">
                        {r.priority} priority
                      </Badge>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
