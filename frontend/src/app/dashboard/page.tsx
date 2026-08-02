"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import SignInModal from "@/components/SignInModal";
import {
  getCurrentUser,
  getUserUsage,
  isAuthenticated,
  CurrentUser,
  UsageStats,
} from "@/lib/api";
import {
  FileText,
  TrendingUp,
  Calendar,
  ArrowRight,
  Loader2,
  LogOut,
} from "lucide-react";
import Link from "next/link";
import { logout } from "@/lib/api";

export default function DashboardPage() {
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [usage, setUsage] = useState<UsageStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showSignIn, setShowSignIn] = useState(false);

  useEffect(() => {
    // A user must be signed in to access the dashboard.
    if (!isAuthenticated()) {
      setLoading(false);
      setShowSignIn(true);
      return;
    }
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    setLoading(true);
    setError("");
    try {
      const currentUser = await getCurrentUser();
      setUser(currentUser);
      const stats = await getUserUsage(currentUser.id);
      setUsage(stats);
    } catch (err) {
      setError("Failed to load dashboard data. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleSignInSuccess = () => {
    setShowSignIn(false);
    loadDashboard();
  };

  const handleLogout = async () => {
    try {
      await logout();
    } catch {
      // Even if the server is unreachable, clear the local session so the
      // user is signed out on the client.
    }
    setUser(null);
    setUsage(null);
    setShowSignIn(true);
  };


  if (loading) {
    return (
      <div className="container mx-auto px-4 py-12 max-w-3xl flex items-center justify-center min-h-[50vh]">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  if (!user) {
    return (
      <div className="container mx-auto px-4 py-12 max-w-md">
        <Card>
          <CardHeader>
            <CardTitle>Sign in required</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">
              You need to be signed in to view your dashboard and usage stats.
            </p>
            <Button onClick={() => setShowSignIn(true)} className="w-full">
              Sign in
            </Button>
          </CardContent>
        </Card>

        <SignInModal
          open={showSignIn}
          onClose={() => setShowSignIn(false)}
          onSuccess={handleSignInSuccess}
        />
      </div>
    );
  }

  const usagePercent = usage
    ? Math.min((usage.total_conversions / usage.limit) * 100, 100)
    : 0;


  return (
    <div className="container mx-auto px-4 py-12 max-w-4xl">
      <div className="flex items-center justify-between mb-2">
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <Button variant="outline" size="sm" onClick={handleLogout}>
          <LogOut className="mr-2 h-4 w-4" />
          Sign out
        </Button>
      </div>
      <p className="text-muted-foreground mb-8">
        Welcome back, {user.email}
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
              {usage?.total_conversions ?? 0}
              <span className="text-lg font-normal text-muted-foreground">
                /{usage?.limit ?? 10}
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
            <p className="text-3xl font-bold capitalize">
              {user.subscription_plan || "Free"}
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              {usage?.limit ?? 5} conversions/month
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

      <SignInModal
        open={showSignIn}
        onClose={() => setShowSignIn(false)}
        onSuccess={handleSignInSuccess}
      />
    </div>
  );
}
