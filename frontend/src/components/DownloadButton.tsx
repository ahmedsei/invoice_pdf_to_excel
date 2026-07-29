"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Download, Loader2, Mail, CheckCircle2, ArrowRight } from "lucide-react";
import { exportExcel, getDownloadUrl, createUser } from "@/lib/api";

interface DownloadButtonProps {
  jobId: string;
}

export default function DownloadButton({ jobId }: DownloadButtonProps) {
  const [email, setEmail] = useState("");
  const [isExporting, setIsExporting] = useState(false);
  const [isReady, setIsReady] = useState(false);
  const [filename, setFilename] = useState("");
  const [error, setError] = useState("");

  const handleEmailSubmit = async () => {
    if (!email || !email.includes("@")) {
      setError("Please enter a valid email address.");
      return;
    }
    setError("");
    setIsExporting(true);

    try {
      // Register the user with their email
      await createUser(email);

      // Generate the Excel file
      const result = await exportExcel(jobId);
      setFilename(result.filename);
      setIsReady(true);
    } catch (err: any) {
      console.error("Export failed:", err);
      setError(
        err.response?.data?.detail || "Failed to generate Excel file. Please try again."
      );
    } finally {
      setIsExporting(false);
    }
  };

  const handleDownload = () => {
    const url = getDownloadUrl(jobId);
    window.open(url, "_blank");
  };

  if (isReady) {
    return (
      <div className="space-y-4 animate-scale-in">
        {/* Success message */}
        <div className="rounded-xl border border-green-200 bg-green-50 dark:bg-green-950/30 dark:border-green-800/30 p-4 flex items-center gap-3">
          <div className="h-8 w-8 rounded-full bg-green-100 dark:bg-green-900/50 flex items-center justify-center shrink-0">
            <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
          </div>
          <div>
            <p className="font-medium text-green-800 dark:text-green-200 text-sm">Your Excel file is ready!</p>
            <p className="text-xs text-green-600 dark:text-green-400 mt-0.5">Click below to download your extracted data.</p>
          </div>
        </div>

        {/* Download button */}
        <Button
          onClick={handleDownload}
          className="w-full h-12 text-base gradient-primary border-0 shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all duration-300"
        >
          <Download className="mr-2 h-5 w-5" />
          Download {filename || "Excel File"}
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-4 animate-fade-in-up">
      {/* Email input card */}
      <div className="rounded-xl border bg-gradient-to-br from-muted/50 to-background p-5">
        <div className="flex items-center gap-2.5 mb-3">
          <div className="h-8 w-8 rounded-lg gradient-primary flex items-center justify-center shadow-sm shadow-primary/20">
            <Mail className="h-4 w-4 text-primary-foreground" />
          </div>
          <div>
            <p className="text-sm font-medium">Enter your email to download</p>
            <p className="text-xs text-muted-foreground mt-0.5">
              We'll use this to track your usage and send the download link.
            </p>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-3">
          <div className="flex-1 relative">
            <input
              type="email"
              placeholder="your@email.com"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                setError("");
              }}
              className={`flex h-11 w-full rounded-lg border ${
                error ? "border-red-300 focus-visible:ring-red-400" : "border-input"
              } bg-background px-4 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring transition-all`}
              onKeyDown={(e) => e.key === "Enter" && handleEmailSubmit()}
            />
          </div>
          <Button
            onClick={handleEmailSubmit}
            disabled={isExporting}
            className="h-11 px-6 gradient-primary border-0 shadow-md shadow-primary/20 hover:shadow-lg hover:shadow-primary/30 transition-all duration-300 shrink-0"
          >
            {isExporting ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                Get Excel
                <ArrowRight className="ml-2 h-4 w-4" />
              </>
            )}
          </Button>
        </div>

        {error && (
          <p className="text-xs text-red-500 mt-2 flex items-center gap-1.5">
            <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
            {error}
          </p>
        )}
      </div>

      {/* Privacy note */}
      <p className="text-xs text-center text-muted-foreground">
        Your email is only used for usage tracking. We never spam.
      </p>
    </div>
  );
}
