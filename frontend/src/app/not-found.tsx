import { Metadata } from 'next';
import Link from 'next/link';
import { ArrowRight, Home } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

export const metadata: Metadata = {
  title: 'Page Not Found | DSir',
  description: 'The page you are looking for does not exist.',
};

export default function NotFoundPage() {
  return (
    <div className="min-h-screen bg-background flex items-center justify-center">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <CardTitle className="text-display-lg">404</CardTitle>
          <CardDescription>Page not found</CardDescription>
        </CardHeader>
        <CardContent className="text-center p-8">
          <p className="text-body-md text-muted-foreground mb-6">
            The page you&apos;re looking for doesn&apos;t exist or has been moved.
          </p>
          <div className="flex flex-col gap-3">
            <Link href="/dashboard" className="w-full">
              <Button size="lg" className="w-full">
                <Home className="h-4 w-4 mr-2" /> Back to Dashboard
              </Button>
            </Link>
            <Link href="/" className="w-full">
              <Button variant="outline" size="sm" className="w-full">
                <ArrowRight className="h-3.5 w-3.5 mr-2" /> Go Home
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
