"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { createUser, getUserUsage, UsageStats } from "@/lib/api";
import {
  FileText,
  TrendingUp,
  Calendar,
  ArrowRight,
  Loader2,
} from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const [email, setEmail] = useState("");
  const [userId, setUserId] = useState("");
  const [usage, setUsage] = useState<UsageStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const storedEmail = sessionStorage.getItem("user_email");
    if (storedEmail) {
      setEmail(storedEmail);
      loadDashboard(storedEmail);
    } else {
      setLoading(false);
    }
  }, []);

  const loadDashboard = async (userEmail: string) => {
    setLoading(true);
    try {
      const user = await createUser(userEmail);
      setUserId(user.user_id);
      const stats = await getUserUsage(user.user_id);
      setUsage(stats);
    } catch (err) {
      setError("Failed to load dashboard data.");
    } finally {
      setLoading(false);
    }
  };

  const handleEmailSubmit = async () => {
    if (!email) return;
    sessionStorage.setItem("user_email", email);
    loadDashboard(email);
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-12 max-w-3xl flex items-center justify-center min-h-[50vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!email) {
    return (
      <div className="container mx-auto px-4 py-12 max-w-md">
        <Card>
          <CardHeader>
            <CardTitle>Enter your email</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">
              Enter your email to view your dashboard and usage stats.
            </p>
            <div className="flex gap-3">
              <input
                type="email"
                placeholder="your@email.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                onKeyDown={(e) => e.key === "Enter" && handleEmailSubmit()}
              />
              <Button onClick={handleEmailSubmit}>View</Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const usagePercent = usage
    ? Math.min((usage.invoice_count / usage.quota_limit) * 100, 100)
    : 0;

  return (
    <div className="container mx-auto px-4 py-12 max-w-4xl">
      <h1 className="text-3xl font-bold mb-2">Dashboard</h1>
      <p className="text-muted-foreground mb-8">
        Welcome back, {email}
      </p>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 dark:bg-red-950 dark:border-red-800 p-4 text-sm text-red-800 dark:text-red-200 mb-6">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {/* Usage Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
              <FileText className="h-4 w-4" />
              Conversions Used
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">
              {usage?.invoice_count ?? 0}
              <span className="text-lg font-normal text-muted-foreground">
                /{usage?.quota_limit ?? 5}
              </span>
            </p>
            <Progress value={usagePercent} className="h-2 mt-3" />
            <p className="text-xs text-muted-foreground mt-2">
              {usage?.remaining ?? 0} conversions remaining
            </p>
          </CardContent>
        </Card>

        {/* Plan Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
              <TrendingUp className="h-4 w-4" />
              Current Plan
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">Free</p>
            <p className="text-xs text-muted-foreground mt-2">
              {usage?.quota_limit ?? 5} conversions/month
            </p>
            <Link href="/pricing">
              <Button variant="link" className="p-0 h-auto text-xs mt-2">
                Upgrade plan <ArrowRight className="ml-1 h-3 w-3" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        {/* Period Card */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium text-muted-foreground flex items-center gap-2">
              <Calendar className="h-4 w-4" />
              Billing Period
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm">
              {usage?.period_start
                ? new Date(usage.period_start).toLocaleDateString()
                : "N/A"}{" "}
              —{" "}
              {usage?.period_end
                ? new Date(usage.period_end).toLocaleDateString()
                : "N/A"}
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              Resets at end of period
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-col sm:flex-row gap-4">
          <Link href="/upload">
            <Button>
              <FileText className="mr-2 h-4 w-4" />
              Upload New Invoice
            </Button>
          </Link>
          <Link href="/pricing">
            <Button variant="outline">
              <TrendingUp className="mr-2 h-4 w-4" />
              View Pricing Plans
            </Button>
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}
