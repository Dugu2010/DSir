'use client';

import * as React from 'react';
import { Slot } from '@radix-ui/react-slot';
import { cn } from '@/lib/utils';

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    React.ComponentPropsWithoutRef<typeof Slot> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'destructive' | 'success';
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'icon';
  loading?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading, children, disabled, ...props }, ref) => {
    const baseStyles = 'inline-flex items-center justify-center gap-2 rounded-md font-medium transition-all duration-fast focus-ring disabled:opacity-50 disabled:pointer-events-none whitespace-nowrap';
    
    const variants = {
      primary: 'bg-primary text-primary-foreground hover:bg-primary/90 active:bg-primary',
      secondary: 'bg-secondary text-secondary-foreground hover:bg-secondary/90 active:bg-secondary',
      outline: 'border border-border bg-background hover:bg-accent active:bg-accent',
      ghost: 'bg-transparent hover:bg-accent active:bg-accent',
      destructive: 'bg-destructive text-destructive-foreground hover:bg-destructive/90 active:bg-destructive',
      success: 'bg-success text-success-foreground hover:bg-success/90 active:bg-success',
    };
    
    const sizes = {
      sm: 'h-9 px-3 text-body-xs',
      md: 'h-10 px-4 text-body-sm',
      lg: 'h-11 px-6 text-body-md',
      xl: 'h-12 px-8 text-body-lg',
      icon: 'h-10 w-10 p-0',
    };

    return (
      <ButtonPrimitive
        ref={ref}
        className={cn(baseStyles, variants[variant], sizes[size], className)}
        disabled={disabled || loading}
        {...props}
      >
        {loading && (
          <svg
            className="h-4 w-4 animate-spin"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        )}
        {children}
      </ButtonPrimitive>
    );
  }
);

const ButtonPrimitive = React.forwardRef<HTMLButtonElement, React.ButtonHTMLAttributes<HTMLButtonElement>>(
  ({ className, children, ...props }, ref) => (
    <button ref={ref} className={cn('btn', className)} {...props}>
      {children}
    </button>
  )
);

ButtonPrimitive.displayName = 'ButtonPrimitive';
Button.displayName = 'Button';

export { Button };