"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import {
  ArrowRight,
  CheckCircle2,
  Sparkles,
  ChevronRight,
} from "lucide-react";
import NotifyMeButton from "@/components/NotifyMeButton";

export default function Home() {
  const documentTypes = [
    {
      title: "Invoices",
      description: "Extract invoice numbers, dates, line items, taxes, and totals from PDF invoices.",
      status: "active" as const,
    },
    {
      title: "Receipts",
      description: "Parse receipt data including merchant, date, items, and payment details.",
      status: "coming-soon" as const,
    },
    {
      title: "Bank Statements",
      description: "Extract transactions, balances, and account details from bank statements.",
      status: "coming-soon" as const,
    },
    {
      title: "Purchase Orders",
      description: "Capture PO numbers, vendor info, item details, and order totals.",
      status: "coming-soon" as const,
    },
    {
      title: "Tax Documents",
      description: "Extract tax form data, filing details, and financial summaries.",
      status: "coming-soon" as const,
    },
    {
      title: "Payroll",
      description: "Process payroll documents, earnings statements, and deduction details.",
      status: "coming-soon" as const,
    },
  ];

  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <section className="relative overflow-hidden py-24 md:py-40">
        <div className="absolute inset-0 gradient-subtle" />
        <div className="absolute inset-0 hero-grid" />

        <div className="absolute top-20 left-10 w-72 h-72 bg-primary/5 rounded-full blur-3xl animate-pulse-glow" />
        <div className="absolute bottom-20 right-10 w-96 h-96 bg-accent/5 rounded-full blur-3xl animate-pulse-glow" style={{ animationDelay: "1.5s" }} />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-primary/3 rounded-full blur-3xl" />

        <div className="container mx-auto px-4 relative">
          <div className="flex flex-col items-center text-center max-w-4xl mx-auto">
            <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-8 animate-fade-in-up shadow-sm">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent font-medium">
                Financial document processing, privacy-first
              </span>
            </div>

            <h1 className="text-4xl md:text-7xl font-bold tracking-tight mb-6 animate-fade-in-up delay-100 leading-tight">
              Turn Financial Documents into{" "}
              <span className="gradient-text">Structured Data</span>
              <br />
              Instantly
            </h1>

            <p className="text-lg md:text-xl text-muted-foreground mb-10 max-w-2xl animate-fade-in-up delay-200 leading-relaxed">
              Upload invoices, receipts, bank statements, and more — get structured Excel data in seconds.
              <span className="block md:inline"> Built for bookkeepers, accountants, and finance teams.</span>
            </p>

            <div className="flex flex-col sm:flex-row items-center gap-4 animate-fade-in-up delay-300">
              <Link href="/upload">
                <Button size="lg" className="h-12 px-8 text-base shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all duration-300 gradient-primary border-0">
                  Start Free
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </Link>
              <Link href="/pricing">
                <Button variant="outline" size="lg" className="h-12 px-8 text-base border-2">
                  View Pricing
                  <ChevronRight className="ml-1 h-4 w-4" />
                </Button>
              </Link>
            </div>

            <div className="mt-8 flex items-center gap-2 text-sm text-muted-foreground animate-fade-in-up delay-400">
              <CheckCircle2 className="h-4 w-4 text-green-500" />
              <span>No credit card required.</span>
            </div>
          </div>
        </div>
      </section>

      {/* Supported Document Types Section */}
      <section className="py-24 border-t bg-gradient-to-b from-background to-muted/30">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="font-medium">All Your Financial Documents</span>
            </div>
            <h2 className="text-3xl md:text-5xl font-bold mb-4">
              One Platform for <span className="gradient-text">Every Document</span>
            </h2>
            <p className="text-muted-foreground max-w-lg mx-auto">
              From invoices to payroll — a unified pipeline for all your financial document processing needs.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-6xl mx-auto">
            {documentTypes.map((doc) => (
              <div
                key={doc.title}
                className="group relative flex flex-col p-6 rounded-2xl border bg-card hover:shadow-lg hover:shadow-primary/5 transition-all duration-300 hover:-translate-y-1"
              >
                <div className="flex items-start justify-between mb-4">
                  <h3 className="font-semibold text-lg">{doc.title}</h3>
                  {doc.status === "coming-soon" && (
                    <span className="text-[10px] font-medium text-primary bg-primary/10 px-2 py-0.5 rounded-full">
                      Coming Soon
                    </span>
                  )}
                  {doc.status === "active" && (
                    <span className="text-[10px] font-medium text-green-600 bg-green-100 dark:bg-green-900/30 dark:text-green-400 px-2 py-0.5 rounded-full">
                      Active
                    </span>
                  )}
                </div>
                <p className="text-sm text-muted-foreground leading-relaxed flex-1">
                  {doc.description}
                </p>
                {doc.status === "active" && (
                  <Link
                    href="/upload"
                    className="inline-flex items-center gap-1 text-sm font-medium text-primary mt-4 hover:underline"
                  >
                    Process now <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                )}
                {doc.status === "coming-soon" && (
                  <div className="mt-4">
                    <NotifyMeButton
                      featureKey={doc.title.toLowerCase().replace(/\s+/g, "_")}
                      featureName={doc.title}
                    />
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="py-24 border-t">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="font-medium">Simple 3-Step Process</span>
            </div>
            <h2 className="text-3xl md:text-5xl font-bold mb-4">
              How It <span className="gradient-text">Works</span>
            </h2>
            <p className="text-muted-foreground max-w-lg mx-auto">
              From document to structured data in under a minute. No technical skills needed.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {[
              {
                step: "01",
                title: "Upload Document",
                description: "Drag and drop your financial document. We accept PDFs and scanned documents up to 20MB.",
              },
              {
                step: "02",
                title: "Auto-Extract",
                description: "Our engine extracts all key fields — numbers, dates, line items, totals — automatically.",
              },
              {
                step: "03",
                title: "Download Excel",
                description: "Get a beautifully formatted Excel file instantly. Your data is never stored on our servers.",
              },
            ].map((item) => (
              <div
                key={item.title}
                className="group relative flex flex-col items-center text-center p-8 rounded-2xl border bg-card hover:shadow-lg hover:shadow-primary/5 transition-all duration-300 hover:-translate-y-1"
              >
                <div className="text-4xl font-bold text-primary/20 mb-4 select-none">
                  {item.step}
                </div>

                <h3 className="font-semibold text-lg mb-2">{item.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 border-t bg-gradient-to-b from-muted/30 to-background">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="font-medium">Why Finance Teams Choose Finance DataLink</span>
            </div>
            <h2 className="text-3xl md:text-5xl font-bold mb-4">
              Built for <span className="gradient-text">Professionals</span>
            </h2>
            <p className="text-muted-foreground max-w-lg mx-auto">
              Everything you need to process financial documents, nothing you don't.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-6xl mx-auto">
            {[
              {
                title: "Lightning Fast",
                description: "Process documents in seconds, not minutes. Our optimized pipeline handles even complex documents quickly.",
              },
              {
                title: "Zero Data Retention",
                description: "Your financial data is processed in memory and immediately deleted. No copies, no backups, no storage.",
              },
              {
                title: "Multi-Document Support",
                description: "Invoices, receipts, bank statements, purchase orders, tax docs, and payroll — all in one platform.",
              },
              {
                title: "Excel Export",
                description: "Get professionally formatted Excel files with proper column headers, data types, and formatting.",
              },
              {
                title: "High Accuracy",
                description: "Confidence scoring for every field. Review extracted data before downloading to ensure accuracy.",
              },
              {
                title: "No Sign-Up Required",
                description: "Start processing documents immediately. No account creation, no credit card, no friction.",
              },
            ].map((feature) => (
              <div
                key={feature.title}
                className="group p-6 rounded-xl border bg-card hover:shadow-md hover:shadow-primary/5 transition-all duration-300 hover:-translate-y-0.5"
              >
                <h3 className="font-semibold mb-1">{feature.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Target Audience Section */}
      <section className="py-24 border-t">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="font-medium">Who It's For</span>
            </div>
            <h2 className="text-3xl md:text-5xl font-bold mb-4">
              Designed for <span className="gradient-text">Finance Professionals</span>
            </h2>
            <p className="text-muted-foreground max-w-lg mx-auto">
              Whether you're a solo bookkeeper or a finance team — Finance DataLink scales with you.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {[
              {
                title: "Bookkeepers",
                description: "Automate data entry from client invoices and receipts. Spend less time typing and more time advising.",
                benefits: ["Batch process client documents", "Standardized Excel output", "No more manual data entry"],
              },
              {
                title: "Accountants",
                description: "Extract financial data from bank statements, tax documents, and purchase orders with confidence.",
                benefits: ["Multi-document support", "High-accuracy extraction", "Audit-ready data exports"],
              },
              {
                title: "Finance Teams",
                description: "Streamline accounts payable, receivable, and reconciliation with automated document processing.",
                benefits: ["Team-friendly workflows", "Consistent data formats", "Privacy-first by design"],
              },
            ].map((audience) => (
              <div
                key={audience.title}
                className="group p-8 rounded-2xl border bg-card hover:shadow-lg hover:shadow-primary/5 transition-all duration-300 hover:-translate-y-1"
              >
                <h3 className="text-xl font-bold mb-3">{audience.title}</h3>
                <p className="text-sm text-muted-foreground mb-6 leading-relaxed">
                  {audience.description}
                </p>
                <ul className="space-y-3">
                  {audience.benefits.map((benefit) => (
                    <li key={benefit} className="flex items-start gap-2 text-sm">
                      <CheckCircle2 className="h-4 w-4 text-primary mt-0.5 shrink-0" />
                      <span>{benefit}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Privacy Section */}
      <section className="py-24 border-t bg-gradient-to-b from-muted/30 to-background">
        <div className="container mx-auto px-4">
          <div className="max-w-3xl mx-auto text-center">
            <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
              <Sparkles className="h-4 w-4 text-primary" />
              <span className="font-medium">Zero Retention</span>
            </div>
            <h2 className="text-3xl md:text-4xl font-bold mb-4 leading-tight">
              Your Financial Data Never Leaves{" "}
              <span className="gradient-text">Your Control</span>
            </h2>
            <p className="text-muted-foreground mb-8 leading-relaxed max-w-xl mx-auto">
              We process your documents and immediately delete them. No copies. No backups. No storage.
              Your financial data stays yours — always.
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-lg mx-auto text-left">
              {[
                "No permanent storage of uploaded documents",
                "No retention of extracted data",
                "Instant cleanup after download",
                "GDPR compliant by design",
              ].map((item) => (
                <div key={item} className="flex items-center gap-3">
                  <div className="h-6 w-6 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center shrink-0">
                    <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                  </div>
                  <span className="text-sm">{item}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 border-t">
        <div className="container mx-auto px-4">
          <div className="relative overflow-hidden rounded-3xl gradient-primary p-12 md:p-20 text-center">
            <div className="absolute top-0 right-0 w-64 h-64 bg-white/5 rounded-full blur-3xl" />
            <div className="absolute bottom-0 left-0 w-48 h-48 bg-white/5 rounded-full blur-3xl" />

            <div className="relative">
              <h2 className="text-3xl md:text-5xl font-bold text-primary-foreground mb-4">
                Ready to Streamline Your Workflow?
              </h2>
              <p className="text-primary-foreground/80 text-lg mb-8 max-w-lg mx-auto">
                Upload your first document now. No sign-up, no credit card, no risk.
              </p>
              <Link href="/upload">
                <Button
                  size="lg"
                  className="h-12 px-8 text-base bg-white text-primary hover:bg-white/90 shadow-xl shadow-black/10"
                >
                  Process Your First Document
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
