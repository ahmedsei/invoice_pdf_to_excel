"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Download, Loader2 } from "lucide-react";
import { exportExcel, getDownloadUrl } from "@/lib/api";

interface DownloadButtonProps {
  jobId: string;
}

export default function DownloadButton({ jobId }: DownloadButtonProps) {
  const [isExporting, setIsExporting] = useState(false);
  const [isReady, setIsReady] = useState(false);
  const [filename, setFilename] = useState("");

  const handleExport = async () => {
    setIsExporting(true);
    try {
      const result = await exportExcel(jobId);
      setFilename(result.filename);
      setIsReady(true);
    } catch (error) {
      console.error("Export failed:", error);
      alert("Failed to generate Excel file. Please try again.");
    } finally {
      setIsExporting(false);
    }
  };

  const handleDownload = () => {
    const url = getDownloadUrl(jobId);
    // Open in new tab to trigger download
    window.open(url, "_blank");
  };

  if (isReady) {
    return (
      <Button onClick={handleDownload} className="w-full">
        <Download className="mr-2 h-4 w-4" />
        Download {filename || "Excel"}
      </Button>
    );
  }

  return (
    <Button onClick={handleExport} disabled={isExporting} className="w-full">
      {isExporting ? (
        <>
          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
          Generating Excel...
        </>
      ) : (
        <>
          <Download className="mr-2 h-4 w-4" />
          Generate Excel
        </>
      )}
    </Button>
  );
}
