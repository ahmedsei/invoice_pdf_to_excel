"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { createCheckout, createUser } from "@/lib/api";
import { Check, Loader2, ArrowLeft, FileText } from "lucide-react";
import Link from "next/link";

// African timezones for location-based pricing detection
const AFRICA_TIMEZONES: string[] = [
  "Africa/Abidjan", "Africa/Accra", "Africa/Addis_Ababa", "Africa/Algiers",
  "Africa/Asmara", "Africa/Bamako", "Africa/Bangui", "Africa/Banjul",
  "Africa/Bissau", "Africa/Blantyre", "Africa/Brazzaville", "Africa/Bujumbura",
  "Africa/Cairo", "Africa/Casablanca", "Africa/Ceuta", "Africa/Conakry",
  "Africa/Dakar", "Africa/Dar_es_Salaam", "Africa/Djibouti", "Africa/Douala",
  "Africa/El_Aaiun", "Africa/Freetown", "Africa/Gaborone", "Africa/Harare",
  "Africa/Johannesburg", "Africa/Juba", "Africa/Kampala", "Africa/Khartoum",
  "Africa/Kigali", "Africa/Kinshasa", "Africa/Lagos", "Africa/Libreville",
  "Africa/Lome", "Africa/Luanda", "Africa/Lubumbashi", "Africa/Lusaka",
  "Africa/Malabo", "Africa/Maputo", "Africa/Maseru", "Africa/Mbabane",
  "Africa/Mogadishu", "Africa/Monrovia", "Africa/Nairobi", "Africa/Ndjamena",
  "Africa/Niamey", "Africa/Nouakchott", "Africa/Ouagadougou", "Africa/Porto-Novo",
  "Africa/Sao_Tome", "Africa/Tripoli", "Africa/Tunis", "Africa/Windhoek",
];

function isAfricanUser(): boolean {
  try {
    const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    return AFRICA_TIMEZONES.includes(timezone);
  } catch {
    return false;
  }
}

const basePlans = [
  {
    name: "Free",
    price: "$0",
    period: "/month",
    documents: 10,
    features: [
      "10 documents/month",
      "PDF document support",
      "Excel download",
      "Email-based tracking",
      "No credit card required",
    ],
    priceId: null,
    highlighted: false,
  },
  {
    name: "Starter",
    globalPrice: "$9",
    africaPrice: "$5",
    period: "/month",
    documents: 100,
    features: [
      "100 documents/month",
      "Digital & scanned document support",
      "Excel download",
      "Priority processing",
      "Email support",
    ],
    priceId: "price_starter",
    highlighted: false,
  },
  {
    name: "Professional",
    globalPrice: "$29",
    africaPrice: "$15",
    period: "/month",
    documents: 500,
    features: [
      "500 documents/month",
      "Digital & scanned document support",
      "Excel download",
      "Priority processing",
      "Priority email support",
    ],
    priceId: "price_professional",
    highlighted: true,
    badge: "Most Popular",
  },
  {
    name: "Business",
    globalPrice: "$79",
    africaPrice: "$39",
    period: "/month",
    documents: 2000,
    features: [
      "2,000 documents/month",
      "Digital & scanned document support",
      "Excel download",
      "Highest processing priority",
      "Priority email support",
    ],
    priceId: "price_business",
    highlighted: false,
  },
];

export default function PricingPage() {
  const [email, setEmail] = useState("");
  const [checkoutLoading, setCheckoutLoading] = useState<string | null>(null);
  const [isAfrica, setIsAfrica] = useState(false);

  useEffect(() => {
    setIsAfrica(isAfricanUser());
  }, []);

  // Resolve the display price for each plan based on location
  const plans = basePlans.map((plan) => {
    if (plan.name === "Free") return plan;
    return {
      ...plan,
      price: isAfrica ? plan.africaPrice : plan.globalPrice,
    };
  });

  const handleSubscribe = async (planName: string, priceId: string | null) => {
    if (!priceId) return;

    setCheckoutLoading(planName);

    try {
      const storedEmail = sessionStorage.getItem("user_email") || email;
      if (!storedEmail) {
        alert("Please enter your email first.");
        setCheckoutLoading(null);
        return;
      }

      const user = await createUser(storedEmail);
      const result = await createCheckout(priceId, user.user_id);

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
        <div className="inline-flex items-center gap-2 rounded-full border bg-background/80 backdrop-blur-sm px-4 py-1.5 text-sm mb-4">
          <FileText className="h-4 w-4 text-primary" />
          <span className="font-medium">Simple Pricing</span>
        </div>
        <h1 className="text-4xl font-bold mb-4">Transparent Pricing for Every Team</h1>
        <p className="text-lg text-muted-foreground max-w-xl mx-auto">
          Start free. Upgrade when you need to process more documents. No hidden fees.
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
            {plan.badge && (
              <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                <Badge className="bg-primary text-primary-foreground">
                  {plan.badge}
                </Badge>
              </div>
            )}
            <CardHeader>
              <CardTitle>{plan.name}</CardTitle>
              <div className="mt-2">
                <div className="flex items-baseline gap-1">
                  <span className="text-4xl font-bold">{plan.price}</span>
                  <span className="text-muted-foreground ml-1">
                    {plan.period}
                  </span>
                </div>
              </div>
              <p className="text-sm text-muted-foreground mt-1">
                {plan.documents} documents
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
