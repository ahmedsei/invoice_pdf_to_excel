"use client";

import { ExtractedData } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";

interface ExtractionPreviewProps {
  data: ExtractedData;
}

export default function ExtractionPreview({ data }: ExtractionPreviewProps) {
  // Compute an overall confidence from the per-field confidence scores.
  const scores = Object.values(data.confidence_scores || {});
  const overallConfidence =
    scores.length > 0
      ? scores.reduce((a, b) => a + b, 0) / scores.length
      : 0;

  const confidenceColor =
    overallConfidence >= 0.8
      ? "bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-300 border-green-200 dark:border-green-800"
      : overallConfidence >= 0.5
      ? "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/50 dark:text-yellow-300 border-yellow-200 dark:border-yellow-800"
      : "bg-red-100 text-red-800 dark:bg-red-900/50 dark:text-red-300 border-red-200 dark:border-red-800";


  return (
    <div className="space-y-6">
      {/* Confidence & Missing Fields */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium">Confidence:</span>
          <Badge className={`${confidenceColor} border`}>
            {(overallConfidence * 100).toFixed(0)}%
          </Badge>

        </div>
        {data.missing_fields.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-sm text-muted-foreground">Missing:</span>
            <div className="flex gap-1 flex-wrap">
              {data.missing_fields.map((field) => (
                <Badge key={field} variant="outline" className="text-xs border-amber-300 dark:border-amber-700 text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/30">
                  {field}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </div>

      <Separator />

      {/* Header Fields */}
      <div className="grid grid-cols-2 gap-6">
        <div className="space-y-1">
          <p className="text-xs text-muted-foreground font-medium uppercase tracking-wider">Invoice Number</p>
          <p className="font-semibold text-base">
            {data.invoice_number || (
              <span className="text-muted-foreground italic text-sm font-normal">Not found</span>
            )}
          </p>
        </div>
        <div className="space-y-1">
          <p className="text-xs text-muted-foreground font-medium uppercase tracking-wider">Invoice Date</p>
          <p className="font-semibold text-base">
            {data.invoice_date || (
              <span className="text-muted-foreground italic text-sm font-normal">Not found</span>
            )}
          </p>
        </div>
        <div className="space-y-1">
          <p className="text-xs text-muted-foreground font-medium uppercase tracking-wider">Vendor</p>
          <p className="font-semibold text-base">
            {data.vendor_name || (
              <span className="text-muted-foreground italic text-sm font-normal">Not found</span>
            )}
          </p>
        </div>
        <div className="space-y-1">
          <p className="text-xs text-muted-foreground font-medium uppercase tracking-wider">Customer</p>
          <p className="font-semibold text-base">
            {data.customer_name || (
              <span className="text-muted-foreground italic text-sm font-normal">Not found</span>
            )}
          </p>
        </div>
      </div>

      <Separator />

      {/* Line Items */}
      <div>
        <h3 className="font-semibold mb-3 flex items-center gap-2">
          <span className="h-1.5 w-1.5 rounded-full bg-primary" />
          Line Items
        </h3>
        {data.line_items.length > 0 ? (
          <div className="border rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-muted/70">
                  <th className="text-left p-3 font-semibold text-xs uppercase tracking-wider text-muted-foreground">Description</th>
                  <th className="text-right p-3 font-semibold text-xs uppercase tracking-wider text-muted-foreground">Qty</th>
                  <th className="text-right p-3 font-semibold text-xs uppercase tracking-wider text-muted-foreground">Unit Price</th>
                  <th className="text-right p-3 font-semibold text-xs uppercase tracking-wider text-muted-foreground">Total</th>
                </tr>
              </thead>
              <tbody>
                {data.line_items.map((item, index) => (
                  <tr key={index} className="border-t hover:bg-muted/30 transition-colors">
                    <td className="p-3 font-medium">{item.description}</td>
                    <td className="p-3 text-right">
                      {item.quantity != null ? item.quantity : "—"}
                    </td>
                    <td className="p-3 text-right text-muted-foreground">
                      {item.unit_price != null ? `$${item.unit_price.toFixed(2)}` : "—"}
                    </td>
                    <td className="p-3 text-right font-semibold">
                      {item.total != null ? `$${item.total.toFixed(2)}` : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="rounded-xl border border-dashed p-6 text-center">
            <p className="text-sm text-muted-foreground italic">
              No line items found
            </p>
          </div>
        )}
      </div>

      <Separator />

      {/* Totals */}
      <div className="flex justify-end">
        <div className="w-72 space-y-2 bg-muted/30 rounded-xl p-4 border">
          {data.subtotal != null && (
            <div className="flex justify-between text-sm">
              <span className="text-muted-foreground">Subtotal</span>
              <span>${data.subtotal.toFixed(2)}</span>
            </div>
          )}
          {data.tax_amount != null && (
            <div className="flex justify-between text-sm">
              <span className="text-muted-foreground">Tax</span>
              <span>${data.tax_amount.toFixed(2)}</span>
            </div>
          )}
          {data.total_amount != null && (
            <div className="flex justify-between font-bold text-lg border-t pt-2 mt-2">
              <span className="gradient-text">Total</span>
              <span className="gradient-text">${data.total_amount.toFixed(2)}</span>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
