'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import { AlertTriangle } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { progressApi } from '@/lib/api';

export default function MistakesPage() {
  const [mistakes, setMistakes] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadMistakes();
  }, []);

  const loadMistakes = async () => {
    try {
      const data = await progressApi.mistakes();
      setMistakes(Array.isArray(data) ? data : []);
    } catch (e) {
      console.error('Failed to load mistakes', e);
    } finally {
      setLoading(false);
    }
  };

  const resolveMistake = async (id: string) => {
    try {
      await progressApi.resolveMistake(id);
      setMistakes(mistakes.filter((m) => m.id !== id));
    } catch (e) {
      console.error('Failed to resolve mistake', e);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-display-lg font-semibold text-foreground">Mistake Notebook</h1>
          <p className="text-body-md text-muted-foreground mt-1">
            Review questions you answered incorrectly
          </p>
        </div>
        <Button onClick={loadMistakes} disabled={loading} className="ml-auto">
          {loading ? 'Loading...' : 'Refresh'}
        </Button>
      </div>

      {loading && (
        <div className="flex justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
        </div>
      )}

      {!loading && mistakes.length === 0 && (
        <div className="flex flex-col items-center justify-center py-12 text-center">
          <AlertTriangle className="h-12 w-12 text-muted-foreground mb-3 opacity-50" />
          <h2 className="text-heading-lg">No mistakes to review</h2>
          <p className="text-body-md text-muted-foreground">Great job! All your mistakes have been resolved.</p>
        </div>
      )}

      {!loading && mistakes.length > 0 && (
        <div className="space-y-3">
          {mistakes.map((m) => (
            <Card key={m.id} className="border-l-4 border-destructive/50">
              <CardHeader className="p-4 pb-2 flex flex-row items-center justify-between">
                <div className="flex-1">
                  <CardTitle className="text-heading-sm">Mistake #{mistakes.indexOf(m) + 1}</CardTitle>
                  <p className="text-body-sm text-muted-foreground">
                    Subject: {m.subject_code} &bull; Category: {m.category}
                  </p>
                </div>
                <Badge variant="outline">{m.category}</Badge>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-body-sm text-muted-foreground">
                    Occurred {m.occurrence_count} time(s)
                  </span>
                  <Badge variant="outline">
                    {new Date(m.last_occurred_at).toLocaleDateString()}
                  </Badge>
                </div>
                <div className="flex gap-2">
                  <Button size="sm" onClick={() => resolveMistake(m.id)}>
                    Mark as Resolved
                  </Button>
                  <Button size="sm" variant="outline" asChild>
                    <a href="/practice">Practice Again</a>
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
