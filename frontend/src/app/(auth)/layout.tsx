import { Metadata } from 'next';
import Link from 'next/link';
import { BookOpen } from 'lucide-react';

export const metadata: Metadata = {
  title: 'Sign in',
  description: 'Sign in to your DSir account',
};

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-background flex">
      <div className="hidden lg:flex lg:w-1/2 bg-primary flex-col items-center justify-center p-12">
        <div className="max-w-md text-center">
          <Link href="/" className="flex items-center justify-center gap-2 mb-8">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-foreground">
              <BookOpen className="h-7 w-7 text-primary" />
            </div>
            <span className="text-2xl font-bold text-primary-foreground">DSir</span>
          </Link>
          <h1 className="text-display-lg font-semibold text-primary-foreground mb-4">
            Learn. Practice. Master.
          </h1>
          <p className="text-body-lg text-primary-foreground/80">
            Your AI-powered academic companion for CBSE Commerce.
            Structured curriculum, adaptive practice, intelligent revision, and personalised guidance.
          </p>
        </div>
        <div className="mt-12 w-full max-w-md text-center text-primary-foreground/60 text-body-sm">
          <p>Ready to transform your learning?</p>
        </div>
      </div>
      <div className="flex-1 flex items-center justify-center p-6">
        <div className="w-full max-w-md">{children}</div>
      </div>
    </div>
  );
}