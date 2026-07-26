"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import FileUpload from "@/components/FileUpload";
import ExtractionPreview from "@/components/ExtractionPreview";
import DownloadButton from "@/components/DownloadButton";
import { extractInvoice, createUser, ExtractedData } from "@/lib/api";
import { ArrowLeft, Loader2 } from "lucide-react";
import Link from "next/link";

export default function UploadPage() {
  const [email, setEmail] = useState<string>("");
  const [file, setFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [extractedData, setExtractedData] = useState<ExtractedData | null>(null);
  const [jobId, setJobId] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [step, setStep] = useState<"email" | "upload" | "processing" | "result">("email");

  useEffect(() => {
    const storedEmail = sessionStorage.getItem("user_email");
    if (storedEmail) {
      setEmail(storedEmail);
      setStep("upload");
    }
  }, []);

  const handleEmailSubmit = async () => {
    if (!email) return;
    try {
      await createUser(email);
      sessionStorage.setItem("user_email", email);
      setStep("upload");
    } catch (err) {
      // Even if create fails, allow proceeding
      sessionStorage.setItem("user_email", email);
      setStep("upload");
    }
  };

  const handleFileSelected = async (selectedFile: File) => {
    setFile(selectedFile);
    setError("");
    setExtractedData(null);
    setJobId("");
    setStep("processing");
    setIsProcessing(true);
    setProgress(10);

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setProgress((prev) => Math.min(prev + 15, 90));
      }, 1000);

      const result = await extractInvoice(selectedFile, email);
      clearInterval(progressInterval);
      setProgress(100);
      setExtractedData(result.data);
      setJobId(result.job_id);
      setStep("result");
    } catch (err: any) {
      console.error("Extraction failed:", err);
      setError(
        err.response?.data?.detail || "Failed to process invoice. Please try again."
      );
      setStep("upload");
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="container mx-auto px-4 py-12 max-w-3xl">
      <Link
        href="/"
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Home
      </Link>

      <h1 className="text-3xl font-bold mb-2">Upload Invoice</h1>
      <p className="text-muted-foreground mb-8">
        Upload your invoice PDF and get structured Excel data in seconds.
      </p>

      {/* Email Step */}
      {step === "email" && (
        <Card>
          <CardHeader>
            <CardTitle>Enter your email to start</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex gap-3">
              <input
                type="email"
                placeholder="your@email.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                onKeyDown={(e) => e.key === "Enter" && handleEmailSubmit()}
              />
              <Button onClick={handleEmailSubmit}>Continue</Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Upload Step */}
      {step === "upload" && (
        <div className="space-y-6">
          <FileUpload
            onFileSelected={handleFileSelected}
            isProcessing={isProcessing}
            progress={progress}
          />
          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 dark:bg-red-950 dark:border-red-800 p-4 text-sm text-red-800 dark:text-red-200">
              {error}
            </div>
          )}
        </div>
      )}

      {/* Processing Step */}
      {step === "processing" && (
        <Card>
          <CardContent className="pt-6">
            <FileUpload
              onFileSelected={handleFileSelected}
              isProcessing={isProcessing}
              progress={progress}
            />
          </CardContent>
        </Card>
      )}

      {/* Result Step */}
      {step === "result" && extractedData && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Extracted Data</CardTitle>
            </CardHeader>
            <CardContent>
              <ExtractionPreview data={extractedData} />
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <DownloadButton jobId={jobId} />
            </CardContent>
          </Card>

          <div className="text-center">
            <Button
              variant="outline"
              onClick={() => {
                setFile(null);
                setExtractedData(null);
                setJobId("");
                setError("");
                setStep("upload");
              }}
            >
              Process Another Invoice
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
