import { ArrowLeft } from "lucide-react";
import Link from "next/link";

export default function PrivacyPage() {
  return (
    <div className="container mx-auto px-4 py-12 max-w-3xl">
      <Link
        href="/"
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Home
      </Link>

      <h1 className="text-3xl font-bold mb-8">Privacy Policy</h1>

      <div className="prose prose-sm dark:prose-invert max-w-none space-y-6">
        <section>
          <h2 className="text-xl font-semibold mb-3">1. Zero Retention Policy</h2>
          <p className="text-muted-foreground">
            Finance DataLink is designed with privacy as a core principle. We operate a
            strict zero-retention policy:
          </p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>
              <strong>Uploaded PDFs are never permanently stored.</strong> Your invoice
              PDF is processed in memory and immediately deleted after extraction.
            </li>
            <li>
              <strong>Extracted data is not retained.</strong> Once you download your
              Excel file, the extracted data is removed from our servers.
            </li>
            <li>
              <strong>No backups.</strong> We do not create backups of your invoice
              data or uploaded files.
            </li>
            <li>
              <strong>No data mining.</strong> We do not analyze, train on, or sell
              your invoice data.
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">2. Information We Collect</h2>
          <p className="text-muted-foreground">
            We collect only the minimum information needed to provide our service:
          </p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>
              <strong>Email address:</strong> Used to identify your account and track
              usage limits.
            </li>
            <li>
              <strong>Usage statistics:</strong> Number of invoices processed per
              billing period for quota management.
            </li>
            <li>
              <strong>Payment information:</strong> Processed securely through Stripe.
              We never see or store your payment details.
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">3. How We Use Your Information</h2>
          <p className="text-muted-foreground">
            Your email and usage data are used solely for:
          </p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>Identifying your account</li>
            <li>Tracking your usage quota</li>
            <li>Sending service-related communications (if applicable)</li>
            <li>Processing payments through Stripe</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">4. Data Processing</h2>
          <p className="text-muted-foreground">
            When you upload an invoice PDF:
          </p>
          <ol className="list-decimal pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>The file is uploaded to our server for processing</li>
            <li>Text is extracted using PDF parsing or OCR</li>
            <li>Structured data is generated and presented to you</li>
            <li>You download the Excel file</li>
            <li>The PDF and extracted data are immediately deleted</li>
          </ol>
          <p className="text-muted-foreground mt-2">
            The entire process typically takes seconds. No data persists beyond your
            session.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">5. Third-Party Services</h2>
          <p className="text-muted-foreground">
            We use the following third-party services:
          </p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>
              <strong>Stripe:</strong> Payment processing. Your payment details are
              handled entirely by Stripe. We never see your credit card information.
            </li>
            <li>
              <strong>Supabase (PostgreSQL):</strong> Database hosting for user
              accounts and usage records. No invoice data is stored.
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">6. Data Security</h2>
          <p className="text-muted-foreground">
            We implement appropriate technical and organizational measures to protect
            your data, including encryption in transit (TLS) and secure processing
            environments. Since we do not store invoice data, the risk of data breach
            is minimized.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">7. Your Rights</h2>
          <p className="text-muted-foreground">
            You have the right to:
          </p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>Access your account data (email and usage stats)</li>
            <li>Delete your account and associated data</li>
            <li>Export your data</li>
            <li>Withdraw consent at any time</li>
          </ul>
          <p className="text-muted-foreground mt-2">
            To exercise these rights, contact us at privacy@financedatalink.com.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">8. Contact</h2>
          <p className="text-muted-foreground">
            If you have questions about this privacy policy, please contact us at
            privacy@financedatalink.com.
          </p>
        </section>

        <p className="text-sm text-muted-foreground border-t pt-6">
          Last updated: July 2026
        </p>
      </div>
    </div>
  );
}
