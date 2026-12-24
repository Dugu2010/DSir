import { describe, it, expect } from 'vitest';
import { sanitiseHtml, safeHtml, isSafeUrl } from './security';

describe('sanitiseHtml', () => {
  it('returns empty string for null/undefined input', () => {
    expect(sanitiseHtml(null as unknown as string)).toBe('');
    expect(sanitiseHtml(undefined as unknown as string)).toBe('');
    expect(sanitiseHtml('')).toBe('');
  });

  it('removes script tags', () => {
    const dirty = '<script>alert("xss")</script>';
    const clean = sanitiseHtml(dirty);
    expect(clean).not.toContain('<script>');
    expect(clean).not.toContain('alert');
  });

  it('removes event handlers', () => {
    const dirty = '<img src="x" onerror="alert(1)">';
    const clean = sanitiseHtml(dirty);
    expect(clean).not.toContain('onerror');
  });

  it('removes javascript: URLs', () => {
    const dirty = '<a href="javascript:alert(1)">click</a>';
    const clean = sanitiseHtml(dirty);
    expect(clean).not.toContain('javascript:');
  });

  it('removes iframes', () => {
    const dirty = '<iframe src="https://evil.com"></iframe>';
    const clean = sanitiseHtml(dirty);
    expect(clean).not.toContain('<iframe');
  });

  it('removes object and embed tags', () => {
    expect(sanitiseHtml('<object data="evil.swf"></object>')).not.toContain('<object');
    expect(sanitiseHtml('<embed src="evil.swf">')).not.toContain('<embed');
  });

  it('removes form elements', () => {
    expect(sanitiseHtml('<form><input></form>')).not.toContain('<form');
    expect(sanitiseHtml('<input type="text">')).not.toContain('<input');
    expect(sanitiseHtml('<button>click</button>')).not.toContain('<button');
  });

  it('preserves safe formatting elements', () => {
    const clean = sanitiseHtml('<p><strong>bold</strong> and <em>italic</em></p>');
    expect(clean).toContain('<p>');
    expect(clean).toContain('<strong>');
    expect(clean).toContain('<em>');
  });

  it('preserves headings', () => {
    const clean = sanitiseHtml('<h1>Heading</h1><h3>Subheading</h3>');
    expect(clean).toContain('<h1>');
    expect(clean).toContain('<h3>');
  });

  it('preserves lists', () => {
    const clean = sanitiseHtml('<ul><li>Item 1</li><li>Item 2</li></ul>');
    expect(clean).toContain('<ul>');
    expect(clean).toContain('<li>');
  });

  it('preserves tables', () => {
    const clean = sanitiseHtml('<table><tr><td>Cell</td></tr></table>');
    expect(clean).toContain('<table>');
    expect(clean).toContain('<td>');
  });

  it('preserves code blocks', () => {
    const clean = sanitiseHtml('<pre><code>const x = 1;</code></pre>');
    expect(clean).toContain('<pre>');
    expect(clean).toContain('<code>');
  });

  it('preserves safe http/https links', () => {
    const clean = sanitiseHtml('<a href="https://example.com">link</a>');
    expect(clean).toContain('https://example.com');
    expect(clean).toContain('<a');
  });

  it('preserves mailto links', () => {
    const clean = sanitiseHtml('<a href="mailto:test@example.com">email</a>');
    expect(clean).toContain('mailto:test@example.com');
  });

  it('handles mathematical notation safely', () => {
    const clean = sanitiseHtml('<p>E = mc<sup>2</sup> and H<sub>2</sub>O</p>');
    expect(clean).toContain('<sup>');
    expect(clean).toContain('<sub>');
  });

  it('safeHtml returns object with __html property', () => {
    const result = safeHtml('<p>safe content</p>');
    expect(result).toHaveProperty('__html');
    expect(typeof result.__html).toBe('string');
  });
});

describe('isSafeUrl', () => {
  it('accepts https URLs', () => {
    expect(isSafeUrl('https://example.com')).toBe(true);
  });

  it('accepts http URLs', () => {
    expect(isSafeUrl('http://example.com')).toBe(true);
  });

  it('accepts mailto URLs', () => {
    expect(isSafeUrl('mailto:test@example.com')).toBe(true);
  });

  it('rejects javascript URLs', () => {
    expect(isSafeUrl('javascript:alert(1)')).toBe(false);
  });

  it('rejects data URLs', () => {
    expect(isSafeUrl('data:text/html,<script>alert(1)</script>')).toBe(false);
  });

  it('rejects invalid URLs', () => {
    expect(isSafeUrl('not-a-url')).toBe(false);
    expect(isSafeUrl('')).toBe(false);
  });
});
