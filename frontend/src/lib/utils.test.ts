import { describe, it, expect, vi } from 'vitest';
import {
  formatCurrency,
  formatNumber,
  formatDate,
  formatRelativeTime,
  formatDuration,
  truncate,
  slugify,
  generateId,
  debounce,
  throttle,
  isValidEmail,
  getInitials,
  clamp,
  percentage,
  roundTo,
  parseJsonSafe,
  deepClone,
  omit,
  pick,
  cn,
} from '@/lib/utils';

describe('formatCurrency', () => {
  it('formats a number as INR currency', () => {
    expect(formatCurrency(1000)).toContain('1,000');
    expect(formatCurrency(1000)).toContain('₹');
  });

  it('handles zero', () => {
    expect(formatCurrency(0)).toContain('0');
  });
});

describe('formatNumber', () => {
  it('formats with Indian numbering system', () => {
    expect(formatNumber(100000)).toContain('1,00,000');
  });
});

describe('formatDate', () => {
  it('formats a date string', () => {
    const result = formatDate('2026-01-15');
    expect(result).toContain('15');
    expect(result).toContain('2026');
  });

  it('formats a Date object', () => {
    const result = formatDate(new Date('2026-06-10'));
    expect(result).toContain('10');
  });
});

describe('formatRelativeTime', () => {
  it('returns Today for same day', () => {
    expect(formatRelativeTime(new Date())).toBe('Today');
  });

  it('returns Tomorrow for next day', () => {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    expect(formatRelativeTime(tomorrow)).toBe('Tomorrow');
  });

  it('returns days ago for past dates', () => {
    const yesterday = new Date();
    yesterday.setDate(yesterday.getDate() - 1);
    expect(formatRelativeTime(yesterday)).toBe('1 day ago');
  });
});

describe('formatDuration', () => {
  it('formats minutes under an hour', () => {
    expect(formatDuration(30)).toBe('30 min');
  });

  it('formats hours and minutes', () => {
    expect(formatDuration(90)).toBe('1h 30m');
    expect(formatDuration(120)).toBe('2h');
  });
});

describe('truncate', () => {
  it('returns original string if within limit', () => {
    expect(truncate('hello', 10)).toBe('hello');
  });

  it('truncates with ellipsis', () => {
    expect(truncate('hello world', 8)).toBe('hello w…');
  });
});

describe('slugify', () => {
  it('converts to lowercase kebab-case', () => {
    expect(slugify('Hello World')).toBe('hello-world');
    expect(slugify('Accountancy Class 11!')).toBe('accountancy-class-11');
  });
});

describe('generateId', () => {
  it('generates an ID with optional prefix', () => {
    const id = generateId('user');
    expect(id).toMatch(/^user_/);
    expect(id.length).toBeGreaterThan(5);
  });

  it('generates unique IDs', () => {
    const ids = new Set();
    for (let i = 0; i < 100; i++) {
      ids.add(generateId());
    }
    expect(ids.size).toBe(100);
  });
});

describe('debounce', () => {
  it('delays function execution', async () => {
    const fn = vi.fn();
    const debounced = debounce(fn, 100);

    debounced();
    debounced();
    debounced();

    expect(fn).not.toHaveBeenCalled();

    await new Promise((resolve) => setTimeout(resolve, 150));
    expect(fn).toHaveBeenCalledTimes(1);
  });
});

describe('throttle', () => {
  it('calls function immediately then limits rate', async () => {
    const fn = vi.fn();
    const throttled = throttle(fn, 100);

    throttled();
    throttled();
    expect(fn).toHaveBeenCalledTimes(1);

    await new Promise((resolve) => setTimeout(resolve, 150));
    throttled();
    expect(fn).toHaveBeenCalledTimes(2);
  });
});

describe('isValidEmail', () => {
  it('validates email addresses', () => {
    expect(isValidEmail('user@example.com')).toBe(true);
    expect(isValidEmail('student@dsir.app')).toBe(true);
  });

  it('rejects invalid emails', () => {
    expect(isValidEmail('not-an-email')).toBe(false);
    expect(isValidEmail('missing@domain')).toBe(false);
    expect(isValidEmail('')).toBe(false);
  });
});

describe('getInitials', () => {
  it('returns initials from name', () => {
    expect(getInitials('John Doe')).toBe('JD');
    expect(getInitials('Alice')).toBe('A');
    expect(getInitials('')).toBe('');
  });
});

describe('clamp', () => {
  it('clamps value within range', () => {
    expect(clamp(5, 0, 10)).toBe(5);
    expect(clamp(-1, 0, 10)).toBe(0);
    expect(clamp(15, 0, 10)).toBe(10);
  });
});

describe('percentage', () => {
  it('calculates percentage', () => {
    expect(percentage(50, 100)).toBe(50);
    expect(percentage(0, 100)).toBe(0);
    expect(percentage(100, 100)).toBe(100);
    expect(percentage(10, 0)).toBe(0);
  });
});

describe('roundTo', () => {
  it('rounds to specified decimals', () => {
    expect(roundTo(3.14159, 2)).toBe(3.14);
    expect(roundTo(3.14159, 0)).toBe(3);
  });
});

describe('parseJsonSafe', () => {
  it('parses valid JSON', () => {
    expect(parseJsonSafe('{"a": 1}', {})).toEqual({ a: 1 });
  });

  it('returns fallback for invalid JSON', () => {
    expect(parseJsonSafe('not json', { default: true })).toEqual({ default: true });
  });
});

describe('deepClone', () => {
  it('creates a deep copy', () => {
    const obj = { a: 1, b: { c: 2 } };
    const clone = deepClone(obj);
    expect(clone).toEqual(obj);
    expect(clone).not.toBe(obj);
    clone.b.c = 99;
    expect(obj.b.c).toBe(2);
  });
});

describe('omit', () => {
  it('removes specified keys', () => {
    const obj = { a: 1, b: 2, c: 3 };
    expect(omit(obj, ['a', 'c'])).toEqual({ b: 2 });
  });
});

describe('pick', () => {
  it('keeps only specified keys', () => {
    const obj = { a: 1, b: 2, c: 3 };
    expect(pick(obj, ['a', 'c'])).toEqual({ a: 1, c: 3 });
  });
});

describe('cn', () => {
  it('merges class names', () => {
    expect(cn('a', 'b')).toBe('a b');
    expect(cn('a', false, 'c')).toBe('a c');
    expect(cn('a', null, undefined, 'b')).toBe('a b');
  });
});
