import type { Metadata, Viewport } from 'next';
import { Geist, Geist_Mono, Newsreader } from 'next/font/google';
import './styles/globals.css';
import { Providers } from './providers';

const geistSans = Geist({
  subsets: ['latin'],
  variable: '--font-sans',
  display: 'swap',
});

const geistMono = Geist_Mono({
  subsets: ['latin'],
  variable: '--font-mono',
  display: 'swap',
});

const newsreader = Newsreader({
  subsets: ['latin'],
  variable: '--font-serif',
  display: 'swap',
  weight: ['300', '400', '500', '600', '700'],
});

export const metadata: Metadata = {
  title: {
    default: 'DSir — Learn. Practice. Master.',
    template: '%s | DSir',
  },
  description: 'AI-powered adaptive learning platform for CBSE Commerce students',
  keywords: ['education', 'learning', 'CBSE', 'Commerce', 'Accountancy', 'Business Studies', 'Economics', 'AI tutor'],
  authors: [{ name: 'DSir Team' }],
  creator: 'DSir',
  publisher: 'DSir',
  robots: 'index, follow',
  openGraph: {
    type: 'website',
    locale: 'en_IN',
    url: 'https://dsir.app',
    siteName: 'DSir',
    title: 'DSir — Learn. Practice. Master.',
    description: 'AI-powered adaptive learning platform for CBSE Commerce students',
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: 'DSir - AI Learning Platform',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'DSir — Learn. Practice. Master.',
    description: 'AI-powered adaptive learning platform for CBSE Commerce students',
    images: ['/og-image.png'],
  },
  verification: {
    google: 'google-site-verification-code',
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#F7F6F2' },
    { media: '(prefers-color-scheme: dark)', color: '#1a1d1a' },
  ],
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5,
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body
        className={`${geistSans.variable} ${geistMono.variable} ${newsreader.variable} antialiased`}
      >
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}