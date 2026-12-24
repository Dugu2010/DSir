import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Contact DSir',
  description: 'Get in touch with the DSir team for support, questions, or feedback.',
};

export default function ContactPage() {
  return (
    <div className="min-h-screen bg-background py-12 px-4">
      <div className="max-w-3xl mx-auto">
        <nav className="mb-8">
          <a href="/" className="text-body-sm text-muted-foreground hover:text-primary transition-colors">
            ← Back to home
          </a>
        </nav>

        <h1 className="text-display-lg font-semibold text-foreground mb-8">Contact Us</h1>

        <section className="mb-12">
          <h2 className="text-heading-lg font-semibold text-foreground mb-6">Support</h2>
          <p className="text-body-sm text-muted-foreground mb-4">
            Have a question about your account, billing, or using the platform? We&apos;re here to help.
          </p>
          <div className="p-6 rounded-xl bg-background border border-border">
            <p className="text-body-sm font-medium text-foreground mb-2">Email: support@dsir.app</p>
            <p className="text-body-sm text-muted-foreground">
              We typically respond within 1-2 business days. Please include your registered email
              address and a description of your issue.
            </p>
          </div>
        </section>

        <section className="mb-12">
          <h2 className="text-heading-lg font-semibold text-foreground mb-6">Privacy &amp; Data</h2>
          <p className="text-body-sm text-muted-foreground mb-4">
            Questions about your data, privacy rights, or account deletion?
          </p>
          <div className="p-6 rounded-xl bg-background border border-border">
            <p className="text-body-sm font-medium text-foreground mb-2">Email: privacy@dsir.app</p>
            <p className="text-body-sm text-muted-foreground">
              For account deletion requests, data exports, or privacy concerns, contact our
              data protection team directly.
            </p>
          </div>
        </section>

        <section className="mb-12">
          <h2 className="text-heading-lg font-semibold text-foreground mb-6">Legal</h2>
          <p className="text-body-sm text-muted-foreground mb-4">
            For legal inquiries, terms of service questions, or compliance matters:
          </p>
          <div className="p-6 rounded-xl bg-background border border-border">
            <p className="text-body-sm font-medium text-foreground mb-2">Email: legal@dsir.app</p>
          </div>
        </section>

        <section className="mb-12">
          <h2 className="text-heading-lg font-semibold text-foreground mb-6">Help Center</h2>
          <p className="text-body-sm text-muted-foreground mb-4">
            Browse our self-help resources for common questions:
          </p>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2">
            <li><a href="/help/how-it-works" className="text-primary hover:underline">How DSir works</a></li>
            <li><a href="/help/curriculum" className="text-primary hover:underline">Understanding the CBSE curriculum</a></li>
            <li><a href="/help/ai-tutor" className="text-primary hover:underline">Using the AI tutor</a></li>
            <li><a href="/help/practice-exams" className="text-primary hover:underline">Practice sessions and examinations</a></li>
            <li><a href="/help/revision" className="text-primary hover:underline">Spaced repetition and mistake notebook</a></li>
          </ul>
        </section>
      </div>
    </div>
  );
}
