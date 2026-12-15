'use client';

import * as React from 'react';
import { TooltipProvider } from '@/components/ui/tooltip';

export function LayoutProviders({ children }: { children: React.ReactNode }) {
  return (
    <TooltipProvider>
      {children}
    </TooltipProvider>
  );
}