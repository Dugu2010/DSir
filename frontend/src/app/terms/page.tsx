import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Terms of Service',
  description: 'DSir Terms of Service - Terms and conditions for using the platform',
};

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-background py-12 px-4">
      <div className="max-w-3xl mx-auto">
        <nav className="mb-8">
          <a href="/" className="text-body-sm text-muted-foreground hover:text-primary transition-colors">
            ← Back to home
          </a>
        </nav>

        <h1 className="text-display-lg font-semibold text-foreground mb-8">Terms of Service</h1>

        <p className="text-body-sm text-muted-foreground mb-6">
          Last updated: December 2025
        </p>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">1. Agreement to Terms</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            By accessing and using DSir ("we", "us", "our"), you agree to be bound by these Terms of
            Service. If you do not agree, please discontinue use of the platform.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">2. Eligibility</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            You must be at least 13 years old to use DSir. By creating an account, you represent that
            you meet this age requirement and have the capacity to enter into a binding agreement.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">3. Accounts</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            You are responsible for maintaining the confidentiality of your account credentials and for
            all activities that occur under your account. Notify us immediately of any unauthorised use.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">4. User Content</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            You retain ownership of content you upload or create on DSir. By uploading content, you grant
            us a licence to store, process, and display it for the purpose of providing the service,
            including AI-powered analysis and tutoring.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">5. AI-Generated Content</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            The AI tutor provides educational assistance based on AI models. Responses may contain errors
            or omissions. You should verify important information with your teachers or official CBSE
            materials. We do not guarantee the accuracy of AI-generated content.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">6. Acceptable Use</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            You agree not to:
          </p>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2 mb-4">
            <li>Use the platform for any unlawful purpose</li>
            <li>Attempt to reverse-engineer or scrape platform data</li>
            <li>Share your account credentials with others</li>
            <li>Upload content that violates intellectual property rights</li>
            <li>Interfere with the platform&apos;s security or performance</li>
          </ul>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">7. Termination</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            We may suspend or terminate your account at any time, with or without notice, for violation
            of these Terms. Upon termination, your access to the platform ends immediately.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">8. Disclaimer of Warranties</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            The platform is provided on an "as is" basis without warranties of any kind, express or
            implied, including merchantability, fitness for a particular purpose, or non-infringement.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">9. Limitation of Liability</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            To the maximum extent permitted by law, DSir shall not be liable for any indirect,
            incidental, special, consequential, or punitive damages arising from your use of the platform.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">10. Governing Law</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            These Terms shall be governed by and construed in accordance with the laws of India,
            without regard to conflict of law principles.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">11. Changes to Terms</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            We may update these Terms from time to time. We will notify you of material changes through
            the platform or via email. Your continued use constitutes acceptance of the updated Terms.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">12. Contact Us</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            For questions about these Terms, contact us at:
          </p>
          <p className="text-body-sm text-muted-foreground mb-4">
            legal@dsir.app
          </p>
        </section>
      </div>
    </div>
  );
}
