import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Privacy Policy',
  description: 'DSir Privacy Policy - How we collect, use, and protect your data',
};

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-background py-12 px-4">
      <div className="max-w-3xl mx-auto">
        <nav className="mb-8">
          <a href="/" className="text-body-sm text-muted-foreground hover:text-primary transition-colors">
            ← Back to home
          </a>
        </nav>

        <h1 className="text-display-lg font-semibold text-foreground mb-8">Privacy Policy</h1>

        <p className="text-body-sm text-muted-foreground mb-6">
          Last updated: December 2025
        </p>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">1. Introduction</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            DSir ("we", "us", "our") is committed to protecting your privacy. This Privacy Policy explains
            how we collect, use, disclose, and safeguard your information when you use our AI-powered
            adaptive learning platform for CBSE Commerce students.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">2. Information We Collect</h2>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2 mb-4">
            <li>
              <strong className="text-foreground">Account information:</strong> name, email address, and
              encrypted password when you register for an account.
            </li>
            <li>
              <strong className="text-foreground">Learning data:</strong> curriculum progress, mastery
              scores, practice attempts, examination results, mistake records, and revision history.
            </li>
            <li>
              <strong className="text-foreground">AI conversation data:</strong> messages exchanged with
              the AI tutor, including subject context and learning preferences.
            </li>
            <li>
              <strong className="text-foreground">Preferences:</strong> theme, language, study goals,
              notification settings, and accessibility options.
            </li>
            <li>
              <strong className="text-foreground">Uploaded content:</strong> documents and images you
              upload for analysis by the AI tutor (textbook questions, handwritten solutions, etc.).
            </li>
          </ul>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">3. How We Use Your Information</h2>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2 mb-4">
            <li>To provide and personalise your learning experience</li>
            <li>To track progress and generate mastery insights</li>
            <li>To power AI tutoring responses tailored to your level</li>
            <li>To authenticate and secure your account</li>
            <li>To communicate about your account and learning progress</li>
            <li>To improve our platform and services</li>
          </ul>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">4. AI Provider Data Processing</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            DSir uses third-party AI providers (OpenAI, Anthropic, Google) to power the AI tutor feature.
            When you interact with the AI tutor, your messages and context may be sent to these providers
            for processing. We do not sell your data to AI providers, and we do not use your data to train
            their models unless you explicitly consent.
          </p>
          <p className="text-body-sm text-muted-foreground mb-4">
            Review each provider&apos;s privacy policy for their data handling practices:
          </p>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2 mb-4">
            <li><a href="https://openai.com/policies/privacy-policy" className="text-primary hover:underline" rel="noopener noreferrer" target="_blank">OpenAI Privacy Policy</a></li>
            <li><a href="https://www.anthropic.com/legal/privacy" className="text-primary hover:underline" rel="noopener noreferrer" target="_blank">Anthropic Privacy Policy</a></li>
            <li><a href="https://policies.google.com/privacy" className="text-primary hover:underline" rel="noopener noreferrer" target="_blank">Google Privacy Policy</a></li>
          </ul>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">5. Data Sharing</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            We do not sell, rent, or share your personal data with third parties for marketing purposes.
            We may share data only with:
          </p>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2 mb-4">
            <li>Service providers that operate our platform (hosting, databases, analytics)</li>
            <li>AI providers for processing your tutoring requests</li>
            <li>Legal authorities when required by law</li>
          </ul>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">6. Data Retention and Deletion</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            We retain your data as long as your account is active. You may request deletion of your
            account and all associated personal data at any time through the Account Settings page.
            Deleted data cannot be recovered.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">7. Your Rights</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            Depending on your location, you may have the right to:
          </p>
          <ul className="list-disc list-inside text-body-sm text-muted-foreground space-y-2 mb-4">
            <li>Access your personal data</li>
            <li>Correct inaccurate data</li>
            <li>Request deletion of your data</li>
            <li>Export your data in a portable format</li>
            <li>Withdraw consent where applicable</li>
          </ul>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">8. Cookies and Tracking</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            DSir uses essential cookies for authentication and session management. We do not use
            non-essential tracking cookies or analytics without your consent. You may manage cookie
            preferences through your browser settings.
          </p>
        </section>

        <section className="mb-8">
          <h2 className="text-heading-lg font-semibold text-foreground mb-4">9. Contact Us</h2>
          <p className="text-body-sm text-muted-foreground leading-relaxed mb-4">
            If you have questions about this Privacy Policy or your data, please contact us at:
          </p>
          <p className="text-body-sm text-muted-foreground mb-4">
            privacy@dsir.app
          </p>
        </section>
      </div>
    </div>
  );
}
