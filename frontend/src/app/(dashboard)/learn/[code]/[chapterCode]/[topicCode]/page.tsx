'use client';

import * as React from 'react';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ChevronRight, BookOpen, FileText, Play, CheckCircle2 } from 'lucide-react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';

interface TopicPageProps {
  params: { code: string; chapterCode: string; topicCode: string };
}

export default function TopicPage({ params }: TopicPageProps) {
  const subjectCode = params.code;
  const chapterCode = params.chapterCode;
  const topicCode = params.topicCode;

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
              <h1 className="text-display-lg font-semibold text-foreground">Lesson: Accounting Equation</h1>
              <p className="text-body-md text-muted-foreground mt-1">
                Understand the fundamental accounting equation: Assets = Liabilities + Capital
              </p>
            </div>
            <div className="flex items-center gap-3">
              <Progress value={75} className="w-48" />
              <span className="text-body-sm font-medium">75% Complete</span>
            </div>
          </div>
        </CardHeader>

        <CardContent className="p-6 pt-0">
          <div className="prose prose-lg text-foreground max-w-none">
            <h2>What is the Accounting Equation?</h2>
            <p>
              The accounting equation is the foundation of double-entry bookkeeping. It states that:
            </p>
            <p className="font-mono text-lg font-semibold text-primary my-4">
              Assets = Liabilities + Owner&rsquo;s Capital
            </p>
            <p>
              Every transaction affects at least two accounts, keeping the equation always balanced.
              This ensures the integrity of financial records.
            </p>

            <h3 className="mt-6 mb-2">Components</h3>
            <ul className="list-disc list-inside space-y-2 mb-4">
              <li><strong>Assets:</strong> Resources owned by the business (Cash, Machinery, Stock)</li>
              <li><strong>Liabilities:</strong> Obligations payable (Loans, Creditors, Bills Payable)</li>
              <li><strong>Capital:</strong> Owner&rsquo;s investment in the business</li>
            </ul>

            <h3 className="mt-6 mb-2">Worked Example</h3>
            <p>
              Ram starts business with ₹1,00,000 cash:
            </p>
            <ul className="list-disc list-inside space-y-1 mb-4">
              <li>Cash (Asset) increases by ₹1,00,000</li>
              <li>Capital (Owner&rsquo;s claim) increases by ₹1,00,000</li>
              <li>Equation: Assets ₹1,00,000 = Liabilities ₹0 + Capital ₹1,00,000 ✓</li>
            </ul>

            <Separator />
          </div>

          <div className="mt-8 flex items-center justify-between">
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
