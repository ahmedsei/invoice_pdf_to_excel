"use client";

import { ExtractedData } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";

interface ExtractionPreviewProps {
  data: ExtractedData;
}

export default function ExtractionPreview({ data }: ExtractionPreviewProps) {
  const confidenceColor =
    data.confidence >= 0.8
      ? "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-100"
      : data.confidence >= 0.5
      ? "bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-100"
      : "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-100";

  return (
    <div className="space-y-6">
      {/* Confidence & Missing Fields */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium">Confidence:</span>
          <Badge className={confidenceColor}>
            {(data.confidence * 100).toFixed(0)}%
          </Badge>
        </div>
        {data.missing_fields.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-sm text-muted-foreground">Missing:</span>
            <div className="flex gap-1 flex-wrap">
              {data.missing_fields.map((field) => (
                <Badge key={field} variant="outline" className="text-xs">
                  {field}
                </Badge>
              ))}
            </div>
          </div>
        )}
      </div>

      <Separator />

      {/* Header Fields */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <p className="text-xs text-muted-foreground mb-1">Invoice Number</p>
          <p className="font-medium">
            {data.invoice_number || (
              <span className="text-muted-foreground italic">Not found</span>
            )}
          </p>
        </div>
        <div>
          <p className="text-xs text-muted-foreground mb-1">Invoice Date</p>
          <p className="font-medium">
            {data.invoice_date || (
              <span className="text-muted-foreground italic">Not found</span>
            )}
          </p>
        </div>
        <div>
          <p className="text-xs text-muted-foreground mb-1">Vendor</p>
          <p className="font-medium">
            {data.vendor_name || (
              <span className="text-muted-foreground italic">Not found</span>
            )}
          </p>
        </div>
        <div>
          <p className="text-xs text-muted-foreground mb-1">Customer</p>
          <p className="font-medium">
            {data.customer_name || (
              <span className="text-muted-foreground italic">Not found</span>
            )}
          </p>
        </div>
      </div>

      <Separator />

      {/* Line Items */}
      <div>
        <h3 className="font-semibold mb-3">Line Items</h3>
        {data.line_items.length > 0 ? (
          <div className="border rounded-lg overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-muted">
                  <th className="text-left p-3 font-medium">Description</th>
                  <th className="text-right p-3 font-medium">Qty</th>
                  <th className="text-right p-3 font-medium">Unit Price</th>
                  <th className="text-right p-3 font-medium">Total</th>
                </tr>
              </thead>
              <tbody>
                {data.line_items.map((item, index) => (
                  <tr key={index} className="border-t">
                    <td className="p-3">{item.description}</td>
                    <td className="p-3 text-right">{item.quantity}</td>
                    <td className="p-3 text-right">
                      ${item.unit_price.toFixed(2)}
                    </td>
                    <td className="p-3 text-right font-medium">
                      ${item.total.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-muted-foreground italic">
            No line items found
          </p>
        )}
      </div>

      <Separator />

      {/* Totals */}
      <div className="flex justify-end">
        <div className="w-64 space-y-2">
          {data.subtotal !== undefined && (
            <div className="flex justify-between text-sm">
              <span className="text-muted-foreground">Subtotal</span>
              <span>${data.subtotal.toFixed(2)}</span>
            </div>
          )}
          {data.tax !== undefined && (
            <div className="flex justify-between text-sm">
              <span className="text-muted-foreground">Tax</span>
              <span>${data.tax.toFixed(2)}</span>
            </div>
          )}
          {data.total !== undefined && (
            <div className="flex justify-between font-bold text-lg border-t pt-2">
              <span>Total</span>
              <span>${data.total.toFixed(2)}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
