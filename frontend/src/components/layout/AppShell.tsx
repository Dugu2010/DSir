"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { cn } from "@/lib/utils";
import { useAuth } from "@/lib/auth";
import { users } from "@/lib/api";
import { useTheme } from "@/lib/theme";
import {
  Sun, BookOpen, PenLine, Layers, Sparkles,
  Bell, Menu, X, LogOut, Moon, User as UserIcon, Settings,
  Megaphone, ClipboardCheck, CalendarDays, Library, Mail,
  BarChart3, ClipboardList, GraduationCap, Trophy, Medal,
  FolderKanban, MessagesSquare, BookMarked, ChevronDown,
  PanelLeftClose, PanelLeftOpen, Ellipsis,
} from "lucide-react";
import { useState, useCallback, useEffect } from "react";
import { PageLoader } from "@/components/ui/States";

type NavItem = { href: string; label: string; icon: React.ElementType };

const primaryNav: NavItem[] = [
  { href: "/dashboard", label: "Today", icon: Sun },
  { href: "/courses", label: "Courses", icon: BookOpen },
  { href: "/practice", label: "Practice", icon: PenLine },
  { href: "/revision", label: "Revision", icon: Layers },
  { href: "/ai", label: "AI Tutor", icon: Sparkles },
];

const moreGroups: { label: string; items: NavItem[] }[] = [
  {
    label: "School",
    items: [
      { href: "/classroom", label: "Class feed", icon: Megaphone },
      { href: "/assignments", label: "Assignments", icon: ClipboardCheck },
      { href: "/calendar", label: "Calendar", icon: CalendarDays },
      { href: "/library", label: "Library", icon: Library },
      { href: "/messages", label: "Messages", icon: Mail },
    ],
  },
  {
    label: "Progress",
    items: [
      { href: "/progress", label: "Progress", icon: BarChart3 },
      { href: "/quizzes", label: "Quizzes", icon: ClipboardList },
      { href: "/exams", label: "Mock exams", icon: GraduationCap },
      { href: "/achievements", label: "Achievements", icon: Trophy },
      { href: "/leaderboard", label: "Leaderboard", icon: Medal },
      { href: "/projects", label: "Projects", icon: FolderKanban },
      { href: "/discussions", label: "Discussions", icon: MessagesSquare },
    ],
  },
  {
    label: "You",
    items: [
      { href: "/bookmarks", label: "Bookmarks", icon: BookMarked },
      { href: "/notifications", label: "Notifications", icon: Bell },
      { href: "/profile", label: "Profile", icon: UserIcon },
      { href: "/settings", label: "Settings", icon: Settings },
    ],
  },
];

const adminItems: NavItem[] = [
  { href: "/admin", label: "Admin home", icon: BarChart3 },
  { href: "/admin/ai", label: "AI Course Generator", icon: Sparkles },
];

const moreHrefs = [
  ...moreGroups.flatMap((group) => group.items.map((item) => item.href)),
  ...adminItems.map((item) => item.href),
];

// Pages that require a signed-in user. Course browsing stays public so
// prospective students can explore the catalog before enrolling.
const protectedPathnames = [
  "/dashboard", "/practice", "/quizzes", "/projects", "/revision", "/ai",
  "/achievements", "/leaderboard", "/discussions", "/classroom", "/assignments",
  "/calendar", "/messages", "/library", "/exams", "/companion", "/bookmarks",
  "/notifications", "/settings", "/profile", "/admin", "/progress",
];

function isProtected(pathname: string): boolean {
  if (protectedPathnames.some((p) => pathname === p || pathname.startsWith(p + "/"))) {
    return true;
  }
  // Learning interface requires a session (browsing a course page does not).
  return /\/courses\/[^/]+\/learn($|\/)/.test(pathname);
}

// Focused study surfaces drop the app chrome: the player, an exercise and an
// exam each bring a single clear task and their own way back.
function isFocusRoute(pathname: string): boolean {
  return (
    /\/courses\/[^/]+\/learn($|\/)/.test(pathname) ||
    /^\/practice\/[^/]+/.test(pathname) ||
    /^\/quizzes\/[^/]+/.test(pathname)
  );
}

const BARE_ROUTES = [
  "/", "/login", "/signup", "/forgot-password", "/reset-password", "/verify-email", "/companion",
];

const navLinkBase =
  "group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors duration-150";

function NavLink({
  href,
  label,
  icon: Icon,
  isActive,
  collapsed,
  onNavigate,
}: {
  href: string;
  label: string;
  icon: React.ElementType;
  isActive: boolean;
  collapsed?: boolean;
  onNavigate?: () => void;
}) {
  return (
    <Link
      href={href}
      onClick={onNavigate}
      aria-current={isActive ? "page" : undefined}
      title={collapsed ? label : undefined}
      className={cn(
        navLinkBase,
        collapsed && "justify-center px-0",
        isActive
          ? "bg-coral-500/10 text-ink dark:bg-coral-500/15"
          : "text-ink-secondary hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
      )}
    >
      <Icon
        className={cn(
          "h-[18px] w-[18px] flex-shrink-0",
          isActive ? "text-coral-700 dark:text-coral-400" : "text-ink-tertiary group-hover:text-ink-secondary"
        )}
        aria-hidden="true"
      />
      {!collapsed && <span className="truncate">{label}</span>}
      {!collapsed && isActive && (
        <span className="ml-auto h-1.5 w-1.5 rounded-full bg-coral-500" aria-hidden="true" />
      )}
      {collapsed && <span className="sr-only">{label}</span>}
    </Link>
  );
}

function Brand({ compact }: { compact?: boolean }) {
  return (
    <Link href="/dashboard" className="flex items-center gap-2.5" aria-label="DSir home">
      <span className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-coral-500">
        <GraduationCap className="h-4 w-4 text-white" aria-hidden="true" />
      </span>
      {!compact && (
        <span className="font-display text-lg font-semibold tracking-tight text-ink">DSir</span>
      )}
    </Link>
  );
}

function ThemeButton() {
  const { resolvedTheme, toggleTheme } = useTheme();
  const label = resolvedTheme === "dark" ? "Switch to light mode" : "Switch to dark mode";
  return (
    <button
      type="button"
      onClick={toggleTheme}
      className="rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
      title={label}
      aria-label={label}
    >
      {resolvedTheme === "dark" ? (
        <Sun className="h-[18px] w-[18px]" aria-hidden="true" />
      ) : (
        <Moon className="h-[18px] w-[18px]" aria-hidden="true" />
      )}
    </button>
  );
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout, isAuthenticated, isLoading } = useAuth();
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerMoreOpen, setDrawerMoreOpen] = useState(false);
  const [moreOpen, setMoreOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);

  const { data: unreadNotifs } = useQuery({
    queryKey: ["unread-notifications"],
    queryFn: () => users.getNotifications(1, true),
    enabled: isAuthenticated,
  });
  const unreadCount = unreadNotifs?.total ?? 0;

  const isAdmin = !!user && (user.role === "admin" || user.role === "superadmin");
  const isBare = BARE_ROUTES.includes(pathname);
  const requiresAuth = isProtected(pathname);
  const focus = isFocusRoute(pathname);
  const inMore = moreHrefs.some((href) => pathname === href || pathname.startsWith(href + "/"));
  const isAiRoute = pathname === "/ai";

  // Restore the sidebar preference after mount (localStorage is browser-only).
  useEffect(() => {
    try {
      setCollapsed(localStorage.getItem("dsir-sidebar-collapsed") === "1");
    } catch {
      /* ignore */
    }
  }, []);

  // Open the More group when the learner lands inside one of its pages.
  useEffect(() => {
    if (inMore) {
      setMoreOpen(true);
      setDrawerMoreOpen(true);
    }
  }, [inMore]);

  // Close the mobile drawer on navigation.
  useEffect(() => {
    setDrawerOpen(false);
  }, [pathname]);

  const toggleCollapsed = useCallback(() => {
    setCollapsed((value) => {
      const next = !value;
      try {
        localStorage.setItem("dsir-sidebar-collapsed", next ? "1" : "0");
      } catch {
        /* ignore */
      }
      return next;
    });
  }, []);

  const handleLogout = useCallback(() => {
    logout();
  }, [logout]);

  useEffect(() => {
    if (isLoading) return;
    if (requiresAuth && !isAuthenticated) {
      router.replace(`/login?redirect=${encodeURIComponent(pathname)}`);
    }
  }, [isLoading, requiresAuth, isAuthenticated, pathname, router]);

  if (isBare) return <>{children}</>;

  if (requiresAuth && !isAuthenticated) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-surface-secondary dark:bg-night-600">
        <PageLoader label="Checking your session" />
      </div>
    );
  }

  // Focused study surfaces: no sidebar, no bottom bar.
  if (focus) {
    return (
      <div className="min-h-[100dvh] bg-surface-secondary dark:bg-night-600">
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:left-2 focus:top-2 focus:z-[60] focus:rounded-lg focus:bg-coral-500 focus:px-4 focus:py-2 focus:text-sm focus:font-medium focus:text-white"
        >
          Skip to main content
        </a>
        <main id="main-content" className="min-h-[100dvh] min-w-0">
          {children}
        </main>
      </div>
    );
  }

  const primaryLinks = (opts: { collapsed?: boolean; onNavigate?: () => void }) =>
    primaryNav.map((item) => (
      <NavLink
        key={item.href}
        href={item.href}
        label={item.label}
        icon={item.icon}
        collapsed={opts.collapsed}
        onNavigate={opts.onNavigate}
        isActive={pathname === item.href || pathname.startsWith(item.href + "/")}
      />
    ));

  const moreLinks = (onNavigate?: () => void) => (
    <>
      {moreGroups.map((group) => (
        <div key={group.label} className="space-y-0.5">
          <p className="px-3 pb-1 pt-3 text-[10px] font-semibold uppercase tracking-[0.14em] text-ink-tertiary">
            {group.label}
          </p>
          {group.items.map((item) => (
            <NavLink
              key={item.href}
              href={item.href}
              label={item.label}
              icon={item.icon}
              isActive={pathname === item.href || pathname.startsWith(item.href + "/")}
              onNavigate={onNavigate}
            />
          ))}
        </div>
      ))}
      {isAdmin && (
        <div className="space-y-0.5">
          <p className="px-3 pb-1 pt-3 text-[10px] font-semibold uppercase tracking-[0.14em] text-coral-700 dark:text-coral-400">
            Admin
          </p>
          {adminItems.map((item) => (
            <NavLink
              key={item.href}
              href={item.href}
              label={item.label}
              icon={item.icon}
              isActive={pathname === item.href || (item.href !== "/admin" && pathname.startsWith(item.href))}
              onNavigate={onNavigate}
            />
          ))}
        </div>
      )}
    </>
  );

  const userBlock = (compact?: boolean) =>
    user ? (
      compact ? (
        <Link
          href="/profile"
          className="flex h-9 w-9 items-center justify-center rounded-full bg-coral-500/10 text-sm font-semibold text-coral-700 ring-1 ring-coral-500/30 dark:text-coral-400"
          aria-label={`Profile: ${user.display_name}`}
        >
          {user.display_name?.[0]?.toUpperCase() || "U"}
        </Link>
      ) : (
        <div className="flex items-center gap-2.5 rounded-xl px-1 py-1">
          <span className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-full bg-coral-500/10 text-sm font-semibold text-coral-700 ring-1 ring-coral-500/30 dark:text-coral-400">
            {user.display_name?.[0]?.toUpperCase() || "U"}
          </span>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-ink">{user.display_name}</p>
            <p className="truncate text-xs text-ink-tertiary">{user.email}</p>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="rounded-full p-2 text-ink-tertiary transition-colors hover:bg-surface-tertiary hover:text-red-600 dark:hover:bg-white/5"
            title="Sign out"
            aria-label="Sign out"
          >
            <LogOut className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>
      )
    ) : null;

  return (
    <div className="min-h-screen bg-surface-secondary transition-colors duration-300 dark:bg-night-600">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-2 focus:top-2 focus:z-[60] focus:rounded-lg focus:bg-coral-500 focus:px-4 focus:py-2 focus:text-sm focus:font-medium focus:text-white"
      >
        Skip to main content
      </a>

      {/* ── Desktop sidebar ───────────────────────────────────────────── */}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 hidden flex-col border-r border-border bg-surface transition-[width] duration-200 print:hidden lg:flex",
          collapsed ? "w-[76px]" : "w-64"
        )}
        aria-label="Primary navigation"
      >
        <div className={cn("flex h-16 items-center border-b border-border", collapsed ? "justify-center px-2" : "justify-between px-4")}>
          <Brand compact={collapsed} />
          {!collapsed && (
            <button
              type="button"
              onClick={toggleCollapsed}
              className="rounded-full p-2 text-ink-tertiary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
              aria-label="Collapse sidebar"
              title="Collapse sidebar"
            >
              <PanelLeftClose className="h-[18px] w-[18px]" aria-hidden="true" />
            </button>
          )}
        </div>

        <nav className={cn("flex-1 overflow-y-auto scrollbar-thin py-4", collapsed ? "px-3" : "px-3")}>
          <div className="space-y-1">{primaryLinks({ collapsed, onNavigate: undefined })}</div>

          <div className="my-4 h-px bg-border" />

          {collapsed ? (
            <div className="flex flex-col items-center gap-1">
              <button
                type="button"
                onClick={() => {
                  setCollapsed(false);
                  setMoreOpen(true);
                  try {
                    localStorage.setItem("dsir-sidebar-collapsed", "0");
                  } catch {
                    /* ignore */
                  }
                }}
                className="flex w-full flex-col items-center gap-1 rounded-xl px-0 py-2.5 text-xs font-medium text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                title="More"
                aria-label="Show more sections"
              >
                <Ellipsis className="h-[18px] w-[18px]" aria-hidden="true" />
                <span className="text-[10px]">More</span>
              </button>
            </div>
          ) : (
            <>
              <button
                type="button"
                onClick={() => setMoreOpen((value) => !value)}
                aria-expanded={moreOpen}
                aria-controls="more-nav"
                className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
              >
                <Ellipsis className="h-[18px] w-[18px] text-ink-tertiary" aria-hidden="true" />
                <span>More</span>
                <ChevronDown
                  className={cn("ml-auto h-4 w-4 text-ink-tertiary transition-transform", moreOpen && "rotate-180")}
                  aria-hidden="true"
                />
              </button>
              {moreOpen && (
                <div id="more-nav" className="mt-1 space-y-1 animate-fade-in">
                  {moreLinks(undefined)}
                </div>
              )}
            </>
          )}
        </nav>

        <div className={cn("border-t border-border p-3", collapsed && "flex flex-col items-center gap-2")}>
          {collapsed ? (
            <>
              <button
                type="button"
                onClick={toggleCollapsed}
                className="rounded-full p-2 text-ink-tertiary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                aria-label="Expand sidebar"
                title="Expand sidebar"
              >
                <PanelLeftOpen className="h-[18px] w-[18px]" aria-hidden="true" />
              </button>
              {userBlock(true)}
            </>
          ) : (
            userBlock(false)
          )}
        </div>
      </aside>

      {/* ── Mobile drawer (More) ──────────────────────────────────────── */}
      {drawerOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={() => setDrawerOpen(false)}
            aria-hidden="true"
          />
          <div
            role="dialog"
            aria-modal="true"
            aria-label="All sections"
            className="absolute inset-y-0 left-0 flex w-[min(21rem,88vw)] flex-col bg-surface shadow-2xl animate-slide-down"
          >
            <div className="flex h-14 items-center justify-between border-b border-border px-4">
              <Brand />
              <button
                type="button"
                onClick={() => setDrawerOpen(false)}
                className="rounded-full p-2 text-ink-tertiary hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                aria-label="Close menu"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto px-3 py-3 scrollbar-thin" aria-label="More sections">
              <div className="space-y-1">{primaryLinks({ onNavigate: () => setDrawerOpen(false) })}</div>
              <div className="my-3 h-px bg-border" />
              <button
                type="button"
                onClick={() => setDrawerMoreOpen((value) => !value)}
                aria-expanded={drawerMoreOpen}
                aria-controls="drawer-more-nav"
                className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
              >
                <Ellipsis className="h-[18px] w-[18px] text-ink-tertiary" aria-hidden="true" />
                <span>More</span>
                <ChevronDown
                  className={cn("ml-auto h-4 w-4 text-ink-tertiary transition-transform", drawerMoreOpen && "rotate-180")}
                  aria-hidden="true"
                />
              </button>
              {drawerMoreOpen && (
                <div id="drawer-more-nav" className="mt-1 space-y-1 animate-fade-in">
                  {moreLinks(() => setDrawerOpen(false))}
                </div>
              )}
            </nav>
            <div className="border-t border-border p-3">{userBlock(false)}</div>
          </div>
        </div>
      )}

      {/* ── Main column ───────────────────────────────────────────────── */}
      <div className={cn(
        "flex flex-col transition-[padding] duration-200 print:pl-0",
        isAiRoute ? "h-[100dvh] overflow-hidden" : "min-h-screen",
        collapsed ? "lg:pl-[76px]" : "lg:pl-64"
      )}>
        <header className="sticky top-0 z-30 flex h-14 items-center gap-2 border-b border-border bg-surface-secondary/85 px-3 backdrop-blur-xl sm:px-4 print:hidden lg:px-6">
          <button
            type="button"
            onClick={() => setDrawerOpen(true)}
            className="-ml-1 rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5 lg:hidden"
            aria-label="Open menu"
          >
            <Menu className="h-5 w-5" aria-hidden="true" />
          </button>
          <Link href="/dashboard" className="flex items-center gap-2 lg:hidden" aria-label="DSir home">
            <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-coral-500">
              <GraduationCap className="h-3.5 w-3.5 text-white" aria-hidden="true" />
            </span>
            <span className="font-display text-base font-semibold tracking-tight text-ink">DSir</span>
          </Link>

          <p className="hidden font-mono text-[10px] uppercase tracking-[0.18em] text-ink-tertiary lg:block">
            CBSE Class 11 · Study space
          </p>

          <div className="flex-1" />

          <ThemeButton />
          <Link
            href="/notifications"
            className="relative rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
            aria-label={unreadCount > 0 ? `${unreadCount} unread notifications` : "Notifications"}
          >
            <Bell className="h-[18px] w-[18px]" aria-hidden="true" />
            {unreadCount > 0 && (
              <span className="absolute right-1 top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-coral-500 px-1 text-[10px] font-bold text-on-coral ring-2 ring-surface-secondary dark:ring-night-600">
                {unreadCount > 9 ? "9+" : unreadCount}
              </span>
            )}
          </Link>
          {user && (
            <Link
              href="/profile"
              className="flex h-8 w-8 items-center justify-center rounded-full bg-coral-500/10 text-xs font-semibold text-coral-700 ring-1 ring-coral-500/30 dark:text-coral-400 lg:hidden"
              aria-label="Your profile"
            >
              {user.display_name?.[0]?.toUpperCase() || "U"}
            </Link>
          )}
        </header>

        <main
          id="main-content"
          className={cn(
            "mx-auto w-full min-w-0 flex-1 animate-fade-in px-4 pt-5 sm:px-6 print:p-0 lg:px-8 lg:pt-8",
            isAiRoute
              ? "flex min-h-0 flex-col overflow-hidden pb-20 lg:pb-8"
              : "pb-28 lg:pb-12"
          )}
        >
          {children}
        </main>
      </div>

      {/* ── Mobile bottom tabs ────────────────────────────────────────── */}
      <nav
        className="fixed inset-x-0 bottom-0 z-40 border-t border-border bg-surface/95 pb-[env(safe-area-inset-bottom)] backdrop-blur-xl print:hidden lg:hidden"
        aria-label="Primary navigation"
      >
        <ul className="grid grid-cols-5">
          {primaryNav.map((item) => {
            const active = pathname === item.href || pathname.startsWith(item.href + "/");
            const Icon = item.icon;
            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  aria-current={active ? "page" : undefined}
                  className={cn(
                    "flex h-16 flex-col items-center justify-center gap-1 text-[11px] font-medium transition-colors",
                    active ? "text-coral-700 dark:text-coral-400" : "text-ink-tertiary hover:text-ink"
                  )}
                >
                  <span
                    className={cn(
                      "flex h-7 w-12 items-center justify-center rounded-full transition-colors",
                      active && "bg-coral-500/12"
                    )}
                  >
                    <Icon className="h-[18px] w-[18px]" aria-hidden="true" />
                  </span>
                  {item.label}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
    </div>
  );
}
