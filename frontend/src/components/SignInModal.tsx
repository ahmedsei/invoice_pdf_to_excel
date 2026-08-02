"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { X, Loader2, Mail, KeyRound, CheckCircle2 } from "lucide-react";
import { requestLoginCode, verifyLoginCode } from "@/lib/api";


interface SignInModalProps {
  open: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export default function SignInModal({
  open,
  onClose,
  onSuccess,
}: SignInModalProps) {
  const [step, setStep] = useState<"email" | "code">("email");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [devCode, setDevCode] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  if (!open) return null;

  const handleRequestCode = async () => {
    if (!email || !email.includes("@")) {
      setError("Please enter a valid email address.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      const res = await requestLoginCode(email);
      // In development, the backend returns the code in the response.
      if (res.dev_code) {
        setDevCode(res.dev_code);
      }
      setStep("code");
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Failed to send verification code. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleVerify = async () => {
    if (!code.trim()) {
      setError("Please enter the verification code.");
      return;
    }
    setError("");
    setLoading(true);
    try {
      await verifyLoginCode(email, code.trim());
      setStep("email");
      setEmail("");
      setCode("");
      setDevCode("");
      onSuccess();
    } catch (err: any) {
      setError(
        err.response?.data?.detail || "Invalid verification code. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setStep("email");
    setEmail("");
    setCode("");
    setDevCode("");
    setError("");
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={handleClose}
      />

      {/* Modal */}
      <div className="relative w-full max-w-md rounded-2xl border bg-card shadow-2xl animate-scale-in">
        <div className="flex items-center justify-between p-5 border-b">
          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-lg gradient-primary flex items-center justify-center">
              <KeyRound className="h-4 w-4 text-primary-foreground" />
            </div>
            <h2 className="text-lg font-semibold">Sign in to continue</h2>
          </div>
          <button
            onClick={handleClose}
            className="h-8 w-8 rounded-full hover:bg-muted flex items-center justify-center transition-colors"
            aria-label="Close"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-6">
          {step === "email" ? (
            <div className="space-y-4">
              <div>
                <p className="text-sm text-muted-foreground mb-4">
                  You need to be signed in to upload and process documents.
                  Enter your email to receive a one-time verification code.
                </p>
                <Label htmlFor="signin-email" className="text-sm font-medium">
                  Email address
                </Label>
                <div className="relative mt-1.5">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                  <Input
                    id="signin-email"
                    type="email"
                    placeholder="you@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="pl-9"
                    autoFocus
                  />
                </div>
              </div>

              {error && (
                <div className="rounded-lg border border-red-200 bg-red-50 dark:bg-red-950/50 dark:border-red-800/50 p-3 text-sm text-red-800 dark:text-red-200">
                  {error}
                </div>
              )}

              <Button
                onClick={handleRequestCode}
                disabled={loading}
                className="w-full"
              >
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin mr-2" />
                    Sending code...
                  </>
                ) : (
                  "Send verification code"
                )}
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              <div>
                <p className="text-sm text-muted-foreground mb-4">
                  We sent a verification code to{" "}
                  <span className="font-medium text-foreground">{email}</span>.
                  Enter it below to sign in.
                </p>
                <Label htmlFor="signin-code" className="text-sm font-medium">
                  Verification code
                </Label>
                <Input
                  id="signin-code"
                  type="text"
                  inputMode="numeric"
                  placeholder="6-digit code"
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  className="mt-1.5 text-center text-lg tracking-[0.3em] font-mono"
                  maxLength={6}
                  autoFocus
                />
                {devCode && (
                  <div className="mt-3 flex items-center gap-2 rounded-lg border border-green-200 bg-green-50 dark:bg-green-950/30 dark:border-green-800/30 p-3 text-sm text-green-800 dark:text-green-200">
                    <CheckCircle2 className="h-4 w-4 shrink-0" />
                    <span>
                      Dev code: <span className="font-mono font-bold">{devCode}</span>
                    </span>
                  </div>
                )}
              </div>

              {error && (
                <div className="rounded-lg border border-red-200 bg-red-50 dark:bg-red-950/50 dark:border-red-800/50 p-3 text-sm text-red-800 dark:text-red-200">
                  {error}
                </div>
              )}

              <div className="flex gap-3">
                <Button
                  variant="outline"
                  onClick={() => {
                    setStep("email");
                    setCode("");
                    setError("");
                  }}
                  className="flex-1"
                >
                  Back
                </Button>
                <Button
                  onClick={handleVerify}
                  disabled={loading}
                  className="flex-1"
                >
                  {loading ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin mr-2" />
                      Verifying...
                    </>
                  ) : (
                    "Sign in"
                  )}
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
