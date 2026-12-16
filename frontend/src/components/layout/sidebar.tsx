'use client';

import * as React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { cn } from '@/lib/utils';
import {
  Home,
  BookOpen,
  Target,
  FileText,
  RotateCcw,
  Calendar,
  Bot,
  BarChart3,
  FolderOpen,
  Settings,
  ChevronLeft,
  ChevronRight,
  User,
  Bell,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';

const navigation = [
  { name: 'Today', href: '/dashboard', icon: Home },
  { name: 'Learn', href: '/learn', icon: BookOpen },
  { name: 'Practice', href: '/practice', icon: Target },
  { name: 'Examinations', href: '/examinations', icon: FileText },
  { name: 'Revision', href: '/revision', icon: RotateCcw },
  { name: 'Planner', href: '/planner', icon: Calendar },
  { name: 'AI Tutor', href: '/ai-tutor', icon: Bot },
  { name: 'Progress', href: '/progress', icon: BarChart3 },
  { name: 'Resources', href: '/resources', icon: FolderOpen },
];

export function Sidebar({ collapsed = false, onToggle, className }: { collapsed?: boolean; onToggle: () => void; className?: string }) {
  const pathname = usePathname();

  return (
    <aside
      className={cn(
        'fixed left-0 top-0 z-40 h-full border-r border-border bg-sidebar transition-all duration-normal',
        collapsed ? 'w-[72px]' : 'w-[280px]',
        className
      )}
      aria-label="Main navigation"
    >
      <div className="flex h-full flex-col">
        <div className="flex h-16 items-center justify-between border-b border-border px-4">
          {!collapsed && (
            <Link href="/dashboard" className="flex items-center gap-2" aria-label="DSir Home">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
                <BookOpen className="h-5 w-5 text-primary-foreground" aria-hidden="true" />
              </div>
              <span className="font-semibold text-heading-sm text-foreground">DSir</span>
            </Link>
          )}
          <Button
            variant="ghost"
            size="icon"
            onClick={onToggle}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className={cn('h-8 w-8', collapsed && 'justify-center')}
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </Button>
        </div>

        <nav className="flex-1 overflow-hidden" aria-label="Primary navigation">
          <ScrollArea className="h-full pr-2">
            <ul className="flex flex-col gap-1 px-2 py-3" role="list">
              {navigation.map((item) => {
                const isActive = pathname === item.href || pathname.startsWith(`${item.href}/`);
                return (
                  <li key={item.name}>
                    <Link
                      href={item.href}
                      className={cn(
                        'sidebar-link',
                        isActive && 'sidebar-link-active',
                        collapsed && 'justify-center px-2'
                      )}
                      aria-current={isActive ? 'page' : undefined}
                      title={collapsed ? item.name : undefined}
                    >
                      <item.icon className="h-5 w-5 shrink-0" aria-hidden="true" />
                      {!collapsed && <span className="truncate">{item.name}</span>}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </ScrollArea>
        </nav>

        <div className="border-t border-border p-3">
          {!collapsed ? (
            <div className="flex items-center gap-3 px-2">
              <Avatar className="h-9 w-9">
                <AvatarFallback className="text-body-sm font-medium">U</AvatarFallback>
              </Avatar>
              <div className="flex-1 min-w-0">
                <p className="text-body-sm font-medium truncate">Student</p>
                <p className="text-caption text-muted-foreground truncate">Class 11 Commerce</p>
              </div>
            </div>
          ) : (
            <Avatar className="mx-auto h-9 w-9">
              <AvatarFallback className="text-body-sm font-medium">U</AvatarFallback>
            </Avatar>
          )}
        </div>
      </div>
    </aside>
  );
}