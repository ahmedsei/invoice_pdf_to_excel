"use client";

import { useState } from "react";
import { Bell, BellRing, Loader2, CheckCircle2 } from "lucide-react";
import { submitFeatureRequest } from "@/lib/api";

interface NotifyMeButtonProps {
  featureKey: string;
  featureName: string;
}

export default function NotifyMeButton({
  featureKey,
  featureName,
}: NotifyMeButtonProps) {
  const [email, setEmail] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [status, setStatus] = useState<
    "idle" | "success" | "already" | "error"
  >("idle");
  const [message, setMessage] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim()) return;

    setIsSubmitting(true);
    setStatus("idle");

    try {
      const result = await submitFeatureRequest({
        email: email.trim(),
        feature_key: featureKey,
        feature_name: featureName,
      });
      setMessage(result.message);
      setStatus("success");
    } catch (err: any) {
      // Check if it's a duplicate (409 Conflict) or other error
      if (err.response?.status === 409) {
        setMessage(
          `You're already on the notification list for ${featureName}!`
        );
        setStatus("already");
      } else {
        setMessage(
          err.response?.data?.message ||
            "Something went wrong. Please try again."
        );
        setStatus("error");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  // If already subscribed successfully, show a success state
  if (status === "success" || status === "already") {
    return (
      <div className="inline-flex items-center gap-1.5 text-xs font-medium text-green-600 dark:text-green-400 bg-green-50 dark:bg-green-900/20 px-3 py-1.5 rounded-full">
        <CheckCircle2 className="h-3.5 w-3.5" />
        <span>Notified ✓</span>
      </div>
    );
  }

  // If form is open, show the email input
  if (showForm) {
    return (
      <form onSubmit={handleSubmit} className="flex items-center gap-1.5">
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="your@email.com"
          required
          className="w-36 px-2.5 py-1.5 text-xs rounded-lg border border-border bg-background focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary transition-all"
          autoFocus
          disabled={isSubmitting}
        />
        <button
          type="submit"
          disabled={isSubmitting || !email.trim()}
          className="inline-flex items-center gap-1 px-2.5 py-1.5 text-xs font-medium rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isSubmitting ? (
            <Loader2 className="h-3 w-3 animate-spin" />
          ) : (
            <Bell className="h-3 w-3" />
          )}
          <span>Notify</span>
        </button>
        <button
          type="button"
          onClick={() => setShowForm(false)}
          className="px-2 py-1.5 text-xs text-muted-foreground hover:text-foreground transition-colors"
          disabled={isSubmitting}
        >
          Cancel
        </button>
        {status === "error" && (
          <span className="text-xs text-red-500 ml-1">{message}</span>
        )}
      </form>
    );
  }

  // Default: show the "Notify Me" button
  return (
    <button
      onClick={() => setShowForm(true)}
      className="inline-flex items-center gap-1.5 text-xs font-medium text-primary bg-primary/10 hover:bg-primary/20 px-3 py-1.5 rounded-full transition-all duration-200 hover:scale-105 active:scale-95"
    >
      <Bell className="h-3.5 w-3.5" />
      <span>Notify Me</span>
    </button>
  );
}
