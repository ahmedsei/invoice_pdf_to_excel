"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { createCheckout, createUser } from "@/lib/api";
import { Check, Loader2, ArrowLeft } from "lucide-react";
import Link from "next/link";

const plans = [
  {
    name: "Free",
    price: "$0",
    period: "/month",
    conversions: 5,
    features: [
      "5 invoice conversions/month",
      "Digital PDF support",
      "Excel download",
      "Email-based tracking",
      "No credit card required",
    ],
    priceId: null,
    highlighted: false,
  },
  {
    name: "Starter",
    price: "$9",
    period: "/month",
    conversions: 50,
    features: [
      "50 invoice conversions/month",
      "Digital & scanned PDF support",
      "Excel download",
      "Priority processing",
      "Email support",
    ],
    priceId: "price_starter", // Replace with actual Stripe price ID
    highlighted: true,
  },
  {
    name: "Professional",
    price: "$19",
    period: "/month",
    conversions: 150,
    features: [
      "150 invoice conversions/month",
      "Digital & scanned PDF support",
      "Excel download",
      "Priority processing",
      "Priority email support",
    ],
    priceId: "price_professional", // Replace with actual Stripe price ID
    highlighted: false,
  },
  {
    name: "Enterprise",
    price: "$49",
    period: "/month",
    conversions: "Unlimited",
    features: [
      "Unlimited invoice conversions",
      "Digital & scanned PDF support",
      "Excel download",
      "Highest processing priority",
      "Dedicated support",
    ],
    priceId: "price_enterprise", // Replace with actual Stripe price ID
    highlighted: false,
  },
];

export default function PricingPage() {
  const [email, setEmail] = useState("");
  const [checkoutLoading, setCheckoutLoading] = useState<string | null>(null);

  const handleSubscribe = async (planName: string, priceId: string | null) => {
    if (!priceId) return;

    setCheckoutLoading(planName);

    try {
      // Get or create user
      const storedEmail = sessionStorage.getItem("user_email") || email;
      if (!storedEmail) {
        alert("Please enter your email first.");
        setCheckoutLoading(null);
        return;
      }

      const user = await createUser(storedEmail);
      const result = await createCheckout(priceId, user.user_id);

      // Redirect to Stripe checkout
      window.location.href = result.url;
    } catch (err) {
      console.error("Checkout failed:", err);
      alert("Failed to start checkout. Please try again.");
    } finally {
      setCheckoutLoading(null);
    }
  };

  return (
    <div className="container mx-auto px-4 py-12 max-w-6xl">
      <Link
        href="/"
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground mb-8 transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Home
      </Link>

      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4">Simple, Transparent Pricing</h1>
        <p className="text-lg text-muted-foreground max-w-xl mx-auto">
          Start free. Upgrade when you need more conversions. No hidden fees.
        </p>
      </div>

      {/* Email for checkout */}
      <div className="max-w-md mx-auto mb-12">
        <div className="flex gap-3">
          <input
            type="email"
            placeholder="your@email.com (for checkout)"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {plans.map((plan) => (
          <Card
            key={plan.name}
            className={`relative flex flex-col ${
              plan.highlighted
                ? "border-primary shadow-lg shadow-primary/10 scale-105"
                : ""
            }`}
          >
            {plan.highlighted && (
              <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                <Badge className="bg-primary text-primary-foreground">
                  Most Popular
                </Badge>
              </div>
            )}
            <CardHeader>
              <CardTitle>{plan.name}</CardTitle>
              <div className="mt-2">
                <span className="text-4xl font-bold">{plan.price}</span>
                <span className="text-muted-foreground ml-1">
                  {plan.period}
                </span>
              </div>
              <p className="text-sm text-muted-foreground mt-1">
                {plan.conversions} conversions
              </p>
            </CardHeader>
            <CardContent className="flex-1 flex flex-col">
              <ul className="space-y-3 flex-1 mb-6">
                {plan.features.map((feature) => (
                  <li key={feature} className="flex items-start gap-2 text-sm">
                    <Check className="h-4 w-4 text-primary mt-0.5 shrink-0" />
                    <span>{feature}</span>
                  </li>
                ))}
              </ul>
              <Button
                variant={plan.highlighted ? "default" : "outline"}
                className="w-full"
                disabled={!plan.priceId || checkoutLoading === plan.name}
                onClick={() => handleSubscribe(plan.name, plan.priceId)}
              >
                {checkoutLoading === plan.name ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Redirecting...
                  </>
                ) : plan.priceId ? (
                  "Subscribe"
                ) : (
                  "Current Plan"
                )}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      <p className="text-center text-sm text-muted-foreground mt-8">
        All plans include our zero-retention privacy guarantee. Your data is
        never stored.
      </p>
    </div>
  );
}
