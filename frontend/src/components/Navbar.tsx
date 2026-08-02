"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { FileText, Menu, X, ChevronDown } from "lucide-react";

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [docsOpen, setDocsOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 10);
    };
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  const navLinks = [
    { href: "/", label: "Home" },
    { href: "/upload", label: "Upload" },
    { href: "/pricing", label: "Pricing" },
    { href: "/dashboard", label: "Dashboard" },
  ];

  const documentTypes = [
    { label: "Invoices", href: "/upload", icon: "📄" },
    { label: "Receipts", href: "/upload", icon: "🧾", comingSoon: true },
    { label: "Bank Statements", href: "/upload", icon: "🏦", comingSoon: true },
    { label: "Purchase Orders", href: "/upload", icon: "📋", comingSoon: true },
    { label: "Tax Documents", href: "/upload", icon: "📊", comingSoon: true },
    { label: "Payroll", href: "/upload", icon: "👥", comingSoon: true },
  ];

  return (
    <header
      className={`sticky top-0 z-50 w-full transition-all duration-300 ${
        scrolled
          ? "glass border-b shadow-sm"
          : "bg-transparent border-transparent"
      }`}
    >
      <div className="container mx-auto flex h-16 items-center justify-between px-4">
        {/* Logo */}
        <Link href="/" className="flex items-center gap-2 font-bold text-xl group">
          <div className="h-8 w-8 rounded-lg gradient-primary flex items-center justify-center shadow-md shadow-primary/20 group-hover:shadow-lg group-hover:shadow-primary/30 transition-all duration-300">
            <FileText className="h-4 w-4 text-primary-foreground" />
          </div>
          <span className="bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text">
            Finance DataLink
          </span>
        </Link>

        {/* Desktop Nav */}
        <nav className="hidden md:flex items-center gap-1">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground rounded-lg hover:bg-muted/50 transition-all duration-200"
            >
              {link.label}
            </Link>
          ))}

          {/* Document Types Dropdown */}
          <div
            className="relative"
            onMouseEnter={() => setDocsOpen(true)}
            onMouseLeave={() => setDocsOpen(false)}
          >
            <button className="flex items-center gap-1 px-4 py-2 text-sm font-medium text-muted-foreground hover:text-foreground rounded-lg hover:bg-muted/50 transition-all duration-200">
              Document Types
              <ChevronDown className={`h-3.5 w-3.5 transition-transform duration-200 ${docsOpen ? "rotate-180" : ""}`} />
            </button>
            {docsOpen && (
              <div className="absolute top-full right-0 mt-1 w-56 rounded-xl border bg-card shadow-xl backdrop-blur-md animate-scale-in overflow-hidden">
                <div className="p-2 space-y-0.5">
                  {documentTypes.map((doc) => (
                    <Link
                      key={doc.label}
                      href={doc.href}
                      className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm hover:bg-muted/50 transition-colors group"
                    >
                      <span className="text-base">{doc.icon}</span>
                      <div className="flex-1">
                        <span className="font-medium">{doc.label}</span>
                      </div>
                      {doc.comingSoon && (
                        <span className="text-[10px] font-medium text-primary bg-primary/10 px-1.5 py-0.5 rounded-full">
                          Soon
                        </span>
                      )}
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        </nav>

        {/* Desktop CTA */}
        <div className="hidden md:flex items-center gap-3">
          <Link href="/upload">
            <Button size="sm" className="shadow-md shadow-primary/20 hover:shadow-lg hover:shadow-primary/30 transition-all duration-300 gradient-primary border-0">
              Process a Document
            </Button>
          </Link>
        </div>

        {/* Mobile Menu Button */}
        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="md:hidden h-9 w-9 rounded-lg flex items-center justify-center hover:bg-muted transition-colors"
          aria-label="Toggle menu"
        >
          {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile Menu */}
      {mobileOpen && (
        <div className="md:hidden border-t bg-background/95 backdrop-blur-md animate-scale-in">
          <div className="container mx-auto px-4 py-4 space-y-1">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className="block px-4 py-3 text-sm font-medium text-muted-foreground hover:text-foreground rounded-lg hover:bg-muted transition-all duration-200"
              >
                {link.label}
              </Link>
            ))}

            {/* Mobile Document Types */}
            <div className="pt-2 pb-1">
              <p className="px-4 py-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                Document Types
              </p>
              {documentTypes.map((doc) => (
                <Link
                  key={doc.label}
                  href={doc.href}
                  onClick={() => setMobileOpen(false)}
                  className="flex items-center gap-3 px-4 py-2.5 text-sm text-muted-foreground hover:text-foreground rounded-lg hover:bg-muted transition-all duration-200"
                >
                  <span>{doc.icon}</span>
                  <span>{doc.label}</span>
                  {doc.comingSoon && (
                    <span className="text-[10px] font-medium text-primary bg-primary/10 px-1.5 py-0.5 rounded-full ml-auto">
                      Soon
                    </span>
                  )}
                </Link>
              ))}
            </div>

            <div className="pt-3">
              <Link href="/upload" onClick={() => setMobileOpen(false)}>
                <Button className="w-full gradient-primary border-0 shadow-md shadow-primary/20">
                  Process a Document
                </Button>
              </Link>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
