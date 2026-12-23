'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { RefreshCw, AlertCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';

export default function ErrorPage({
  error,
  reset,
}: {
  error: Error;
  reset: () => void;
}) {
  const [attempted, setAttempted] = useState(false);
  const router = useRouter();

  useEffect(() => {
    if (attempted) {
      setAttempted(false);
    }
  }, [attempted]);

  return (
    <div className="min-h-screen bg-background flex items-center justify-center">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <AlertCircle className="mx-auto h-8 w-8 text-destructive mb-3" />
          <CardTitle className="text-heading-lg">Something went wrong</CardTitle>
        </CardHeader>
        <CardContent className="text-center p-6">
          <p className="text-body-sm text-muted-foreground mb-6">
            We encountered an unexpected error. Please try again or contact support.
          </p>
          <div className="flex flex-col gap-3">
            <Button
              onClick={() => {
                setAttempted(true);
                reset();
              }}
              className="w-full"
            >
              <RefreshCw className="h-4 w-4 mr-2" /> Try Again
            </Button>
            <Button variant="outline" size="sm" onClick={() => router.push('/dashboard')}>
              Go to Dashboard
            </Button>
          </div>
        </CardContent>
        <CardFooter className="text-center pt-0">
          <p className="text-caption text-muted-foreground">
            {error?.message}
          </p>
        </CardFooter>
      </Card>
    </div>
  );
}
