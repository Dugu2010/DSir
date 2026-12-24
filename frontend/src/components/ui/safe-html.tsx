'use client';

import * as React from 'react';
import { sanitiseHtml, safeHtml } from '@/lib/security';

interface SafeHtmlProps {
  html: string;
  className?: string;
  fallback?: React.ReactNode;
}

/**
 * SafeHtml renders potentially untrusted HTML content after sanitisation.
 *
 * Use this instead of dangerouslySetInnerHTML for any HTML that comes from
 * user input, AI generation, or external sources (e.g., question stem_html,
 * explanation_html, lesson content_html, revision card front_html/back_html).
 *
 * Falls back to plain text rendering if sanitisation produces empty output.
 */
export function SafeHtml({ html, className, fallback }: SafeHtmlProps): React.ReactNode {
  if (!html || typeof html !== 'string') {
    return fallback ?? null;
  }

  const sanitised = sanitiseHtml(html);

  // If sanitisation removed everything, show fallback or plain text
  if (!sanitised || sanitised.trim() === '') {
    return fallback ?? <span className={className}>{html.replace(/<[^>]*>/g, '')}</span>;
  }

  return (
    <span className={className} dangerouslySetInnerHTML={safeHtml(sanitised)} />
  );
}
