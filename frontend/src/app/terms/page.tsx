import { ArrowLeft } from "lucide-react";
import Link from "next/link";

export default function TermsPage() {
  return (
    <div className="container mx-auto px-4 py-12 max-w-3xl">
      <Link
        href="/"
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Home
      </Link>

      <h1 className="text-3xl font-bold mb-8">Terms of Service</h1>

      <div className="prose prose-sm dark:prose-invert max-w-none space-y-6">
        <section>
          <h2 className="text-xl font-semibold mb-3">1. Acceptance of Terms</h2>
          <p className="text-muted-foreground">
              By using Finance DataLink ("the Service"), you agree to these Terms of
            Service. If you do not agree, do not use the Service.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">2. Description of Service</h2>
          <p className="text-muted-foreground">
            Finance DataLink is a financial document processing platform that converts
            invoices, receipts, bank statements, purchase orders, tax documents,
            and payroll documents into structured Excel files. The Service processes
            uploaded PDFs, extracts document data, and provides downloadable Excel
            files. Uploaded documents are not permanently stored.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">3. User Responsibilities</h2>
          <p className="text-muted-foreground">You agree to:</p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>Provide accurate email information</li>
            <li>Not upload malicious or illegal content</li>
            <li>Not attempt to abuse the Service or bypass usage limits</li>
            <li>Comply with all applicable laws and regulations</li>
            <li>
              Only upload documents you have the legal right to process
            </li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">4. Usage Limits</h2>
          <p className="text-muted-foreground">
            Free accounts are limited to 10 documents per month. Paid plans
            offer higher limits as described on our pricing page. Usage resets at the
            beginning of each billing period. We reserve the right to suspend accounts
            that exceed their usage limits or abuse the Service.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">5. Payment Terms</h2>
          <p className="text-muted-foreground">
            Paid plans are billed monthly through Stripe. Payments are processed
            securely by Stripe. We do not store payment information. Refunds are
            handled on a case-by-case basis. Contact support@financedatalink.com for
            billing inquiries.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">6. Data Processing</h2>
          <p className="text-muted-foreground">
            Finance DataLink processes financial documents to extract data and generate Excel
            files. We implement a zero-retention policy:
          </p>
          <ul className="list-disc pl-6 mt-2 space-y-2 text-muted-foreground">
            <li>Uploaded documents are deleted immediately after processing</li>
            <li>Extracted data is deleted after Excel download</li>
            <li>No document data is permanently stored</li>
            <li>We do not train AI models on your data</li>
          </ul>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">7. Intellectual Property</h2>
          <p className="text-muted-foreground">
            You retain all rights to your document data and the generated Excel files.
            Finance DataLink retains all rights to the Service software, design, and
            branding.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">8. Limitation of Liability</h2>
          <p className="text-muted-foreground">
            Finance DataLink is provided "as is" without warranty of any kind. We are
            not liable for any damages arising from the use of the Service, including
            but not limited to data loss, business interruption, or financial loss.
            The extraction accuracy depends on the quality of the uploaded document and may
            not be 100% accurate.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">9. Termination</h2>
          <p className="text-muted-foreground">
            We reserve the right to terminate or suspend accounts that violate these
            terms. You may stop using the Service at any time. Upon termination, your
            account data (email and usage records) will be deleted.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">10. Changes to Terms</h2>
          <p className="text-muted-foreground">
            We may update these terms at any time. Users will be notified of material
            changes via email. Continued use of the Service after changes constitutes
            acceptance of the new terms.
          </p>
        </section>

        <section>
          <h2 className="text-xl font-semibold mb-3">11. Contact</h2>
          <p className="text-muted-foreground">
            For questions about these terms, contact legal@financedatalink.com.
          </p>
        </section>

        <p className="text-sm text-muted-foreground border-t pt-6">
          Last updated: July 2026
        </p>
      </div>
    </div>
  );
}
