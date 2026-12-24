/**
 * Security utilities for DSir frontend.
 *
 * Provides HTML sanitisation to prevent XSS when rendering
 * user-generated or AI-generated content that may contain HTML.
 *
 * Uses DOMPurify with a strict allowlist of safe elements and attributes
 * suitable for educational content (formatting, equations, tables, lists).
 */

import DOMPurify from 'dompurify';

// Strict allowlist for educational content.
// Only safe, presentational elements and attributes are permitted.
// Scripts, event handlers, forms, iframes, objects, and dangerous URLs are removed.
const ALLOWED_TAGS = [
  // Text formatting
  'b', 'i', 'em', 'strong', 'u', 's', 'sub', 'sup', 'mark',
  // Links
  'a',
  // Headings
  'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
  // Lists
  'ul', 'ol', 'li',
  // Block-level
  'p', 'br', 'hr', 'div', 'span', 'blockquote', 'pre', 'code',
  // Tables
  'table', 'thead', 'tbody', 'tr', 'th', 'td', 'caption',
  // Definition lists
  'dl', 'dt', 'dd',
  // Horizontal rule
  'hr',
];

// Protocols that are safe for href/src attributes
const ALLOWED_PROTOCOLS = ['http:', 'https:', 'mailto:', 'tel:'];

const ALLOWED_ATTR = [
  // Common safe attributes
  'class', 'id', 'title', 'lang', 'dir',
  // Link attributes (DOMPurify validates protocols for these)
  'href', 'src',
  // Table attributes
  'colspan', 'rowspan', 'scope',
  // Heading attributes
  'align',
];

/**
 * Sanitise an HTML string for safe rendering in the browser.
 *
 * Removes:
 * - <script> tags and event handlers (onclick, onerror, etc.)
 * - Dangerous URLs (javascript:, vbscript:, data: for scripts)
 * - <iframe>, <object>, <embed>, <form>, <input>, <button>
 * - Style attributes that could be used for CSS exfiltration
 *
 * Preserves:
 * - Basic text formatting, headings, lists, tables, code blocks
 * - Safe href/src links (http, https, mailto, tel)
 *
 * @param html - Raw HTML string to sanitise
 * @returns Sanitised HTML string safe for rendering
 */
export function sanitiseHtml(html: string): string {
  if (!html || typeof html !== 'string') {
    return '';
  }

  // Use DOMPurify directly - it auto-initializes with the global window
  // in browser/jsdom environments. The sanitize method is available on
  // the DOMPurify export itself after initialization.
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS,
    ALLOWED_ATTR,
    FORCE_BODY: false,
    WHOLE_DOCUMENT: false,
    RETURN_DOM: false,
    RETURN_DOM_FRAGMENT: false,
  });
}

/**
 * Strip all HTML tags from a string, returning plain text.
 * Used as a fallback when DOMPurify is not available (SSR).
 */
function stripTags(html: string): string {
  return html.replace(/<[^>]*>/g, '');
}

/**
 * Safely render HTML content from an untrusted source.
 *
 * Use this instead of dangerouslySetInnerHTML for any content that
 * may come from user input, AI generation, or external sources.
 *
 * Example:
 *   <div className="prose" dangerouslySetInnerHTML={{ __html: sanitiseHtml(question.stem_html) }} />
 */
export function safeHtml(html: string): { __html: string } {
  return { __html: sanitiseHtml(html) };
}

/**
 * Validate that a URL is safe to use as a link target.
 * Blocks javascript:, data:, vbscript: and other dangerous protocols.
 */
export function isSafeUrl(url: string): boolean {
  try {
    const parsed = new URL(url);
    return ALLOWED_PROTOCOLS.includes(parsed.protocol);
  } catch {
    return false;
  }
}
