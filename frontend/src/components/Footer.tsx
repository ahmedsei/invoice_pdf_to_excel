import Link from "next/link";
import { FileText } from "lucide-react";

export default function Footer() {
  return (
    <footer className="border-t bg-gradient-to-b from-background to-muted/30">
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-10">
          {/* Brand */}
          <div className="col-span-1 md:col-span-2">
            <Link href="/" className="flex items-center gap-2 font-bold text-lg mb-4 group">
              <div className="h-7 w-7 rounded-lg gradient-primary flex items-center justify-center shadow-sm shadow-primary/20">
                <FileText className="h-3.5 w-3.5 text-primary-foreground" />
              </div>
              <span>Finance DataLink</span>
            </Link>
            <p className="text-sm text-muted-foreground max-w-sm leading-relaxed">
              Financial document processing platform for bookkeepers, accountants, and finance teams.
              Extract structured data from invoices, receipts, bank statements, and more.
              Privacy-first, no data retention, pay-as-you-go.
            </p>
          </div>

          {/* Document Types */}
          <div>
            <h3 className="font-semibold text-sm mb-4 text-foreground">Document Types</h3>
            <ul className="space-y-3">
              <li>
                <Link href="/upload" className="text-sm text-muted-foreground hover:text-primary transition-colors duration-200">
                  Invoices
                </Link>
              </li>
              <li>
                <span className="text-sm text-muted-foreground/60 cursor-not-allowed">
                  Receipts <span className="text-[10px] text-primary">(Soon)</span>
                </span>
              </li>
              <li>
                <span className="text-sm text-muted-foreground/60 cursor-not-allowed">
                  Bank Statements <span className="text-[10px] text-primary">(Soon)</span>
                </span>
              </li>
              <li>
                <span className="text-sm text-muted-foreground/60 cursor-not-allowed">
                  Purchase Orders <span className="text-[10px] text-primary">(Soon)</span>
                </span>
              </li>
              <li>
                <span className="text-sm text-muted-foreground/60 cursor-not-allowed">
                  Tax Documents <span className="text-[10px] text-primary">(Soon)</span>
                </span>
              </li>
              <li>
                <span className="text-sm text-muted-foreground/60 cursor-not-allowed">
                  Payroll <span className="text-[10px] text-primary">(Soon)</span>
                </span>
              </li>
            </ul>
          </div>

          {/* Legal Links */}
          <div>
            <h3 className="font-semibold text-sm mb-4 text-foreground">Legal</h3>
            <ul className="space-y-3">
              <li>
                <Link href="/privacy" className="text-sm text-muted-foreground hover:text-primary transition-colors duration-200">
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link href="/terms" className="text-sm text-muted-foreground hover:text-primary transition-colors duration-200">
                  Terms of Service
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="border-t mt-10 pt-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-muted-foreground">
            &copy; {new Date().getFullYear()} Finance DataLink. All rights reserved.
          </p>
          <div className="flex items-center gap-4 text-xs text-muted-foreground">
            <span>Built for bookkeepers & accountants</span>
            <span className="hidden sm:inline">·</span>
            <span>Zero data retention guaranteed</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
