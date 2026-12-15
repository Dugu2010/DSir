'use client';

import * as React from 'react';
import { Sidebar } from '@/components/layout/sidebar';
import { Header } from '@/components/layout/header';
import { LayoutProviders } from '@/components/layout/providers';
import { cn } from '@/lib/utils';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const [sidebarCollapsed, setSidebarCollapsed] = React.useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = React.useState(false);

  return (
    <LayoutProviders>
      <div className="min-h-screen bg-background">
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
        />
        
        <div
          className={cn(
            'transition-all duration-normal lg:pl-[280px]',
            sidebarCollapsed && 'lg:pl-[72px]'
          )}
        >
          <Header onMenuClick={() => setMobileSidebarOpen(true)} />
          
          <main className="p-4 lg:p-6" id="main-content" tabIndex={-1}>
            {children}
          </main>
        </div>

        {mobileSidebarOpen && (
          <div
            className="fixed inset-0 z-50 lg:hidden"
            onClick={() => setMobileSidebarOpen(false)}
            aria-hidden="true"
          >
            <div className="absolute inset-0 bg-black/50" />
            <Sidebar
              collapsed={false}
              onToggle={() => setMobileSidebarOpen(false)}
              className="absolute left-0 top-0 z-50 h-full w-[280px] bg-sidebar border-r border-border shadow-strong"
            />
          </div>
        )}
      </div>
    </LayoutProviders>
  );
}