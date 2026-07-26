"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import {
  ArrowRight,
  FileText,
  Shield,
  Zap,
  Download,
  CreditCard,
  Upload,
} from "lucide-react";
import { useState } from "react";

export default function Home() {
  const [email, setEmail] = useState("");

  const handleStart = () => {
    if (email) {
      sessionStorage.setItem("user_email", email);
      window.location.href = "/upload";
    }
  };

  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <section className="relative overflow-hidden py-20 md:py-32">
        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-background to-primary/5" />
        <div className="container mx-auto px-4 relative">
          <div className="flex flex-col items-center text-center max-w-3xl mx-auto">
            <div className="inline-flex items-center gap-2 rounded-full border bg-muted px-4 py-1.5 text-sm mb-8">
              <Zap className="h-4 w-4 text-primary" />
              <span>Privacy-first invoice processing</span>
            </div>
            <h1 className="text-4xl md:text-6xl font-bold tracking-tight mb-6">
              Turn Invoice PDFs into{" "}
              <span className="text-primary">Excel Files</span> Instantly
            </h1>
            <p className="text-lg md:text-xl text-muted-foreground mb-8 max-w-2xl">
              Upload your invoice PDFs and get structured Excel data in seconds.
              No sign-up required. No data stored. Pay only when you need more.
            </p>
            <div className="flex flex-col sm:flex-row items-center gap-3 w-full max-w-md">
              <input
                type="email"
                placeholder="Enter your email to start"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="flex h-12 w-full rounded-lg border border-input bg-background px-4 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                onKeyDown={(e) => e.key === "Enter" && handleStart()}
              />
              <Button size="lg" className="w-full sm:w-auto" onClick={handleStart}>
                Start Free
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </div>
            <p className="text-sm text-muted-foreground mt-4">
              Free plan: 5 conversions/month. No credit card required.
            </p>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 border-t">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-12">
            How It Works
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            <div className="flex flex-col items-center text-center p-6 rounded-xl border bg-card">
              <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
                <Upload className="h-6 w-6 text-primary" />
              </div>
              <h3 className="font-semibold text-lg mb-2">1. Upload PDF</h3>
              <p className="text-sm text-muted-foreground">
                Drag and drop your invoice PDF. We accept digital and scanned documents up to 20MB.
              </p>
            </div>
            <div className="flex flex-col items-center text-center p-6 rounded-xl border bg-card">
              <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
                <Zap className="h-6 w-6 text-primary" />
              </div>
              <h3 className="font-semibold text-lg mb-2">2. Auto-Extract</h3>
              <p className="text-sm text-muted-foreground">
                Our engine extracts invoice number, date, vendor, line items, taxes, and totals automatically.
              </p>
            </div>
            <div className="flex flex-col items-center text-center p-6 rounded-xl border bg-card">
              <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center mb-4">
                <Download className="h-6 w-6 text-primary" />
              </div>
              <h3 className="font-semibold text-lg mb-2">3. Download Excel</h3>
              <p className="text-sm text-muted-foreground">
                Get a beautifully formatted Excel file instantly. Your data is never stored on our servers.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Privacy Section */}
      <section className="py-20 border-t bg-muted/50">
        <div className="container mx-auto px-4">
          <div className="flex flex-col md:flex-row items-center gap-12 max-w-5xl mx-auto">
            <div className="flex-1">
              <div className="inline-flex items-center gap-2 rounded-full border bg-background px-4 py-1.5 text-sm mb-4">
                <Shield className="h-4 w-4 text-primary" />
                <span>Zero Retention</span>
              </div>
              <h2 className="text-3xl font-bold mb-4">
                Your Data Never Leaves Your Control
              </h2>
              <p className="text-muted-foreground mb-6">
                We process your invoice and immediately delete it. No copies. No backups. No storage.
                Your financial data stays yours.
              </p>
              <ul className="space-y-3">
                {[
                  "No permanent storage of uploaded PDFs",
                  "No retention of extracted data",
                  "Instant cleanup after download",
                  "GDPR compliant by design",
                ].map((item) => (
                  <li key={item} className="flex items-center gap-2 text-sm">
                    <Shield className="h-4 w-4 text-primary shrink-0" />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="flex-1 rounded-xl border bg-card p-8">
              <div className="text-center">
                <FileText className="h-16 w-16 text-primary mx-auto mb-4" />
                <h3 className="font-semibold text-lg mb-2">Free Plan</h3>
                <p className="text-3xl font-bold mb-2">
                  $0<span className="text-lg font-normal text-muted-foreground">/mo</span>
                </p>
                <p className="text-sm text-muted-foreground mb-6">
                  5 free conversions every month
                </p>
                <Link href="/upload">
                  <Button className="w-full">
                    Try Free
                    <ArrowRight className="ml-2 h-4 w-4" />
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Pricing Preview */}
      <section className="py-20 border-t">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-3xl font-bold mb-4">Simple Pricing</h2>
          <p className="text-muted-foreground mb-8 max-w-lg mx-auto">
            Start free. Upgrade when you need more conversions.
          </p>
          <Link href="/pricing">
            <Button variant="outline" size="lg">
              View Plans
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
