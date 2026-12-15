'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { BookOpen, Target, TrendingUp, GraduationCap } from 'lucide-react';
import { toast } from 'sonner';
import { cn } from '@/lib/utils';

const SUBJECTS = [
  { code: 'ACCOUNTANCY', name: 'Accountancy', icon: BookOpen, color: 'text-emerald-600' },
  { code: 'BUSINESS_STUDIES', name: 'Business Studies', icon: Target, color: 'text-blue-600' },
  { code: 'ECONOMICS', name: 'Economics', icon: TrendingUp, color: 'text-amber-600' },
  { code: 'ENGLISH_CORE', name: 'English Core', icon: GraduationCap, color: 'text-violet-600' },
  { code: 'COMPUTER_SCIENCE', name: 'Computer Science', icon: BookOpen, color: 'text-cyan-600' },
];

const onboardingSchema = z.object({
  board: z.enum(['CBSE']),
  current_class: z.enum(['11', '12']),
  academic_session: z.string().min(1, 'Academic session is required'),
  stream: z.enum(['COMMERCE']),
  subjects: z.array(z.string()).min(1, 'Select at least one subject'),
});

type OnboardingForm = z.infer<typeof onboardingSchema>;

export default function OnboardingPage() {
  const router = useRouter();
  const [loading, setLoading] = React.useState(false);

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<OnboardingForm>({
    resolver: zodResolver(onboardingSchema),
    defaultValues: {
      board: 'CBSE',
      current_class: '11',
      academic_session: '2026-27',
      stream: 'COMMERCE',
      subjects: ['ACCOUNTANCY', 'BUSINESS_STUDIES', 'ECONOMICS', 'ENGLISH_CORE'],
    },
  });

  const selectedSubjects = watch('subjects');

  const toggleSubject = (code: string) => {
    const current = selectedSubjects || [];
    if (current.includes(code)) {
      setValue('subjects', current.filter((c) => c !== code), { shouldValidate: true });
    } else {
      setValue('subjects', [...current, code], { shouldValidate: true });
    }
  };

  const onSubmit = async (data: OnboardingForm) => {
    setLoading(true);
    try {
      const token = localStorage.getItem('access_token');
      const response = await fetch('/api/learners/me/onboarding', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(data),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error?.message || 'Onboarding failed');
      }

      toast.success('Welcome to DSir!');
      router.push('/dashboard');
      router.refresh();
    } catch (error) {
      toast.error(error instanceof Error ? error.message : 'Onboarding failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader className="text-center">
        <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-primary">
          <BookOpen className="h-7 w-7 text-primary-foreground" />
        </div>
        <CardTitle className="text-heading-lg">Set up your profile</CardTitle>
        <CardDescription>Help us personalise your learning experience</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          <div className="space-y-2">
            <Label>Education Board</Label>
            <Select
              {...register('board')}
              defaultValue="CBSE"
              disabled
            >
              <SelectTrigger>
                <SelectValue placeholder="Select board" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="CBSE">CBSE (Central Board of Secondary Education)</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="current_class">Current Class</Label>
              <Select {...register('current_class')}>
                <SelectTrigger>
                  <SelectValue placeholder="Select class" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="11">Class 11</SelectItem>
                  <SelectItem value="12">Class 12</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label htmlFor="academic_session">Academic Session</Label>
              <Select {...register('academic_session')}>
                <SelectTrigger>
                  <SelectValue placeholder="Select session" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="2026-27">2026-27</SelectItem>
                  <SelectItem value="2025-26">2025-26</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="space-y-2">
            <Label>Stream</Label>
            <Select
              {...register('stream')}
              defaultValue="COMMERCE"
              disabled
            >
              <SelectTrigger>
                <SelectValue placeholder="Select stream" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="COMMERCE">Commerce</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-2">
            <Label>Subjects</Label>
            <p className="text-body-sm text-muted-foreground">
              Select all subjects you want to study (minimum 1)
            </p>
            <div className="flex flex-wrap gap-2" role="group" aria-label="Subject selection">
              {SUBJECTS.map((subject) => {
                const Icon = subject.icon;
                const isSelected = selectedSubjects.includes(subject.code);
                return (
                  <button
                    key={subject.code}
                    type="button"
                    onClick={() => toggleSubject(subject.code)}
                    className={cn(
                      'flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium transition-all border-2',
                      isSelected
                        ? 'bg-primary text-primary-foreground border-primary shadow-soft'
                        : 'bg-background text-foreground border-border hover:border-primary/50 hover:bg-accent',
                      subject.color
                    )}
                    aria-pressed={isSelected}
                  >
                    <Icon className={cn('h-4 w-4', isSelected ? '' : subject.color)} />
                    {subject.name}
                  </button>
                );
              })}
            </div>
            {errors.subjects && (
              <p className="text-body-xs text-destructive" role="alert">{errors.subjects.message}</p>
            )}
          </div>
        </form>
      </CardContent>
      <CardFooter>
        <Button type="submit" form="onboarding-form" className="w-full" size="lg" loading={loading}>
          Complete Setup
        </Button>
      </CardFooter>
    </Card>
  );
}