"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import FileUpload from "@/components/FileUpload";
import ExtractionPreview from "@/components/ExtractionPreview";
import AppendToWorkbook from "@/components/AppendToWorkbook";
import SignInModal from "@/components/SignInModal";
import { extractInvoice, ExtractedData, isAuthenticated } from "@/lib/api";

import { ArrowLeft, FileText, Sparkles } from "lucide-react";
import Link from "next/link";
import NotifyMeButton from "@/components/NotifyMeButton";



const documentTypes = [
  { id: "invoice", label: "Invoice", icon: "📄", active: true },
  { id: "receipt", label: "Receipt", icon: "🧾", active: false },
  { id: "bank_statement", label: "Bank Statement", icon: "🏦", active: false },
  { id: "purchase_order", label: "Purchase Order", icon: "📋", active: false },
  { id: "tax_document", label: "Tax Document", icon: "📊", active: false },
  { id: "payroll", label: "Payroll", icon: "👥", active: false },
];

export default function UploadPage() {
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [extractedData, setExtractedData] = useState<ExtractedData | null>(null);
  const [jobId, setJobId] = useState<string>("");
  const [error, setError] = useState<string>("");
  const [step, setStep] = useState<"upload" | "processing" | "result">("upload");
  const [selectedDocType, setSelectedDocType] = useState("invoice");
  const [showSignIn, setShowSignIn] = useState(false);
  const [pendingFile, setPendingFile] = useState<File | null>(null);


  // A user must be signed in before they can upload a document.
  const handleFileSelected = async (selectedFile: File) => {
    if (!isAuthenticated()) {
      // Store the file and prompt the user to sign in first.
      setPendingFile(selectedFile);
      setShowSignIn(true);
      return;
    }
    await processFile(selectedFile);
  };

  const processFile = async (selectedFile: File) => {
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

      // The auth token is attached automatically by the API client.
      const result = await extractInvoice(selectedFile);

      clearInterval(progressInterval);
      setProgress(100);
      setExtractedData(result.data);
      setJobId(result.job_id);
      setStep("result");
    } catch (err: any) {
      console.error("Extraction failed:", err);
      setError(
        err.response?.data?.detail || "Failed to process document. Please try again."
      );
      setStep("upload");
    } finally {
      setIsProcessing(false);
    }
  };

  const handleSignInSuccess = () => {
    setShowSignIn(false);
    // If the user selected a file before signing in, process it now.
    if (pendingFile) {
      const f = pendingFile;
      setPendingFile(null);
      processFile(f);
    }
  };


  return (

    <div className="container mx-auto px-4 py-12 max-w-3xl">
      {/* Back link */}
      <Link
        href="/"
        className="inline-flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors group"
      >
        <ArrowLeft className="h-4 w-4 transition-transform group-hover:-translate-x-0.5" />
        Back to Home
      </Link>

      {/* Header */}
      <div className="mb-10">
        <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
          <FileText className="h-4 w-4 text-primary" />
          <span className="font-medium">Document Processing</span>
        </div>
        <h1 className="text-3xl md:text-4xl font-bold mb-2">
          Process a <span className="gradient-text">Document</span>
        </h1>
        <p className="text-muted-foreground">
          Upload your financial document and get structured Excel data in seconds.
        </p>
      </div>

      {/* Document Type Selector */}
      <div className="mb-8">
        <p className="text-sm font-medium mb-3 text-muted-foreground">Document type</p>
        <div className="flex flex-wrap items-center gap-2">
          {documentTypes.map((doc) => (
            <div key={doc.id} className="flex items-center gap-1">
              <button
                onClick={() => doc.active && setSelectedDocType(doc.id)}
                disabled={!doc.active}
                className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                  selectedDocType === doc.id
                    ? "bg-primary text-primary-foreground shadow-sm"
                    : doc.active
                    ? "bg-muted/50 text-muted-foreground hover:bg-muted hover:text-foreground border border-border"
                    : "bg-muted/30 text-muted-foreground/40 cursor-not-allowed border border-dashed border-border/50"
                }`}
              >
                <span>{doc.icon}</span>
                <span>{doc.label}</span>
                {!doc.active && (
                  <span className="text-[9px] font-medium opacity-60 ml-0.5">Soon</span>
                )}
              </button>
              {!doc.active && (
                <NotifyMeButton
                  featureKey={doc.id}
                  featureName={doc.label}
                />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Upload Step */}
      {step === "upload" && (
        <div className="space-y-6 animate-fade-in-up">
          <Card className="border-2 border-dashed border-muted-foreground/20 hover:border-primary/30 transition-colors">
            <CardContent className="pt-6">
              <FileUpload
                onFileSelected={handleFileSelected}
                isProcessing={isProcessing}
                progress={progress}
              />
            </CardContent>
          </Card>

          {error && (
            <div className="rounded-xl border border-red-200 bg-red-50 dark:bg-red-950/50 dark:border-red-800/50 p-4 text-sm text-red-800 dark:text-red-200 flex items-start gap-3">
              <div className="h-5 w-5 rounded-full bg-red-100 dark:bg-red-900/50 flex items-center justify-center shrink-0 mt-0.5">
                <span className="text-xs font-bold">!</span>
              </div>
              <span>{error}</span>
            </div>
          )}

          {/* Trust indicators */}
          <div className="flex flex-wrap items-center justify-center gap-6 text-xs text-muted-foreground">
            <span className="flex items-center gap-1.5">
              <Sparkles className="h-3.5 w-3.5 text-primary" />
              Free plan: 10 documents/month
            </span>
            <span className="flex items-center gap-1.5">
              <svg className="h-3.5 w-3.5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" /></svg>
              Max 20MB
            </span>
            <span className="flex items-center gap-1.5">
              <svg className="h-3.5 w-3.5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" /></svg>
              Zero data retention
            </span>
          </div>
        </div>
      )}

      {/* Processing Step */}
      {step === "processing" && (
        <Card className="animate-scale-in">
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
        <div className="space-y-6 animate-fade-in-up">
          {/* Success banner */}
          <div className="rounded-xl border border-green-200 bg-green-50 dark:bg-green-950/30 dark:border-green-800/30 p-4 flex items-center gap-3">
            <div className="h-8 w-8 rounded-full bg-green-100 dark:bg-green-900/50 flex items-center justify-center shrink-0">
              <svg className="h-4 w-4 text-green-600 dark:text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
            </div>
            <div>
              <p className="font-medium text-green-800 dark:text-green-200 text-sm">Document processed successfully!</p>
              <p className="text-xs text-green-600 dark:text-green-400 mt-0.5">Review the extracted data below, then enter your email to download.</p>
            </div>
          </div>

          {/* Extracted Data */}
          <Card className="overflow-hidden">
            <CardHeader className="bg-muted/30 border-b">
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-primary" />
                Extracted Data
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-6">
              <ExtractionPreview data={extractedData} />
            </CardContent>
          </Card>

          {/* Save Section */}
          <Card className="border-primary/10">
            <CardContent className="pt-6">
              <AppendToWorkbook jobId={jobId} />
            </CardContent>
          </Card>


          {/* Process Another */}
          <div className="text-center pt-2">
            <Button
              variant="outline"
              onClick={() => {
                setExtractedData(null);
                setJobId("");
                setError("");
                setStep("upload");
              }}

              className="border-2"
            >
              Process Another Document
            </Button>
          </div>
        </div>
      )}

      {/* Sign-in modal — shown when a user tries to upload without being signed in */}
      <SignInModal
        open={showSignIn}
        onClose={() => {
          setShowSignIn(false);
          setPendingFile(null);
        }}
        onSuccess={handleSignInSuccess}
      />
    </div>
  );
}


