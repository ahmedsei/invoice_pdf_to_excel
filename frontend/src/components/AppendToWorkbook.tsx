"use client";

import { useState, useRef, useEffect } from "react";
import { Button } from "@/components/ui/button";
import {
  Download,
  Loader2,
  CheckCircle2,
  FileSpreadsheet,
  Upload,
  X,
  Cloud,
  Table,
  ExternalLink,
  RefreshCw,
  Plug,
  Unplug,
  UserRound,
} from "lucide-react";

import SignInModal from "@/components/SignInModal";
import {
  appendToWorkbook,
  exportExcel,
  getDownloadUrl,
  getCloudAuthUrl,
  getCloudConnectionStatus,
  listCloudDestinations,
  appendToCloudDestination,
  SaveDestination,
  CloudProvider,
  CloudDestinationItem,
  isAuthenticated,
  getUserEmail,
} from "@/lib/api";



interface AppendToWorkbookProps {
  jobId: string;
}

interface DestinationOption {
  id: SaveDestination;
  label: string;
  description: string;
  icon: React.ReactNode;
  available: boolean;
}

export default function AppendToWorkbook({ jobId }: AppendToWorkbookProps) {
  const [destination, setDestination] = useState<SaveDestination>("download");
  const [workbookFile, setWorkbookFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isReady, setIsReady] = useState(false);
  const [filename, setFilename] = useState("");
  const [downloadUrl, setDownloadUrl] = useState("");
  const [error, setError] = useState("");
  const workbookInputRef = useRef<HTMLInputElement>(null);

  // Cloud destination state
  const [userEmail, setUserEmail] = useState("");
  const [connected, setConnected] = useState<Record<CloudProvider, boolean>>({
    microsoft: false,
    google: false,
  });
  const [accountInfo, setAccountInfo] = useState<
    Record<CloudProvider, { account_email?: string; account_name?: string }>
  >({
    microsoft: {},
    google: {},
  });
  const [destinations, setDestinations] = useState<CloudDestinationItem[]>([]);
  const [selectedDestination, setSelectedDestination] = useState("");
  const [loadingDestinations, setLoadingDestinations] = useState(false);
  const [connecting, setConnecting] = useState<CloudProvider | null>(null);
  const [appendResult, setAppendResult] = useState<{
    destination: string;
    sheet: string;
    row: number;
    web_url?: string;
  } | null>(null);

  // Sign-in gate state for the export stage
  const [showSignIn, setShowSignIn] = useState(false);
  const [pendingProvider, setPendingProvider] = useState<CloudProvider | null>(
    null
  );


  const destinationOptions: DestinationOption[] = [
    {
      id: "download",
      label: "Download to my computer",
      description: "Generate a formatted Excel file from the extracted data.",
      icon: <Download className="h-5 w-5" />,
      available: true,
    },
    {
      id: "local_workbook",
      label: "Local Excel Workbook (.xlsx)",
      description: "Append this invoice as a new row to an existing workbook.",
      icon: <FileSpreadsheet className="h-5 w-5" />,
      available: true,
    },
    {
      id: "microsoft",
      label: "Microsoft Excel Online",
      description: "Append to a workbook in OneDrive or SharePoint.",
      icon: <Cloud className="h-5 w-5" />,
      available: true,
    },
    {
      id: "google",
      label: "Google Sheets",
      description: "Append to a spreadsheet in Google Drive.",
      icon: <Table className="h-5 w-5" />,
      available: true,
    },
  ];

  // Load the user's email and connection status on mount.
  useEffect(() => {
    if (isAuthenticated()) {
      const email = getUserEmail();
      setUserEmail(email);
      if (email) {
        checkConnections(email);
      }
    }
  }, []);

  const checkConnections = async (email: string) => {
    try {
      const [ms, gs] = await Promise.all([
        getCloudConnectionStatus("microsoft", email),
        getCloudConnectionStatus("google", email),
      ]);
      setConnected({ microsoft: ms.connected, google: gs.connected });
      setAccountInfo({
        microsoft: {
          account_email: ms.account_email,
          account_name: ms.account_name,
        },
        google: {
          account_email: gs.account_email,
          account_name: gs.account_name,
        },
      });
    } catch (err) {
      // Ignore connection check errors; user can connect manually
    }
  };


  const handleWorkbookFile = (file: File) => {
    if (!file.name.toLowerCase().endsWith(".xlsx")) {
      setError("Please select a valid Excel workbook (.xlsx) file.");
      return;
    }
    setError("");
    setWorkbookFile(file);
  };

  // Select a destination. Cloud destinations require the user to be signed in.
  const handleSelectDestination = (dest: SaveDestination) => {
    setError("");
    setWorkbookFile(null);
    setSelectedDestination("");
    setDestination(dest);

    // If the user picks a cloud destination but isn't signed in, prompt them
    // to sign in first. After signing in, they'll be returned to the connect
    // step for that provider.
    if (dest === "microsoft" || dest === "google") {
      if (!isAuthenticated()) {
        setPendingProvider(dest);
        setShowSignIn(true);
      }
    }
  };

  // Called after the user signs in from the export-stage prompt.
  const handleSignInSuccess = () => {
    setShowSignIn(false);
    const email = getUserEmail();
    setUserEmail(email);
    if (email) {
      checkConnections(email);
    }
    // If the user was mid-way through connecting a cloud account, resume.
    if (pendingProvider) {
      const provider = pendingProvider;
      setPendingProvider(null);
      handleConnect(provider);
    }
  };

  const handleConnect = async (provider: CloudProvider) => {
    setError("");
    setConnecting(provider);
    try {
      const email = userEmail || getUserEmail();
      if (!email) {
        // Not signed in — prompt to sign in first.
        setPendingProvider(provider);
        setShowSignIn(true);
        return;
      }
      const { auth_url } = await getCloudAuthUrl(provider, email);
      // Open the OAuth flow in a new tab
      window.open(auth_url, "_blank");
    } catch (err: any) {
      console.error("Connect failed:", err);
      setError(
        err.response?.data?.detail ||
          "This integration is not configured yet. Please set up the provider credentials."
      );
    } finally {
      setConnecting(null);
    }
  };

  const handleLoadDestinations = async (provider: CloudProvider) => {
    setError("");
    setLoadingDestinations(true);
    setDestinations([]);
    setSelectedDestination("");
    try {
      const email = userEmail || getUserEmail();
      const result = await listCloudDestinations(provider, email);
      setDestinations(result.destinations);
    } catch (err: any) {
      console.error("Load destinations failed:", err);
      setError(
        err.response?.data?.detail ||
          "Failed to load your workbooks. Please reconnect your account."
      );
    } finally {
      setLoadingDestinations(false);
    }
  };


  const handleAppend = async () => {
    setError("");
    setIsProcessing(true);

    try {
      if (destination === "download") {
        // Generate the Excel file and download it
        const result = await exportExcel(jobId);
        setFilename(result.filename);
        setDownloadUrl(getDownloadUrl(jobId));
        setIsReady(true);
      } else if (destination === "local_workbook") {
        if (!workbookFile) {
          setError("Please select an Excel workbook (.xlsx) file to append to.");
          setIsProcessing(false);
          return;
        }
        const result = await appendToWorkbook(jobId, workbookFile);
        setFilename(result.filename);
        setDownloadUrl(getDownloadUrl(jobId));
        setIsReady(true);
      } else if (destination === "microsoft" || destination === "google") {
        if (!selectedDestination) {
          setError("Please select a workbook or spreadsheet to append to.");
          setIsProcessing(false);
          return;
        }
        const email = userEmail || getUserEmail();
        const result = await appendToCloudDestination(
          destination,
          email,
          jobId,
          selectedDestination
        );

        setAppendResult({
          destination: result.destination,
          sheet: result.sheet,
          row: result.row,
          web_url: result.web_url,
        });
        setIsReady(true);
      }
    } catch (err: any) {
      console.error("Save failed:", err);
      setError(
        err.response?.data?.error?.message ||
          err.response?.data?.detail ||
          "Failed to save the invoice. Please try again."
      );
    } finally {
      setIsProcessing(false);
    }
  };

  const handleDownload = () => {
    window.open(downloadUrl, "_blank");
  };

  const handleReset = () => {
    setIsReady(false);
    setFilename("");
    setDownloadUrl("");
    setWorkbookFile(null);
    setAppendResult(null);
    setError("");
  };

  const isCloud = destination === "microsoft" || destination === "google";
  const provider: CloudProvider | null = isCloud ? destination : null;
  const isConnected = provider ? connected[provider] : false;

  if (isReady) {
    return (
      <div className="space-y-4 animate-scale-in">
        <div className="rounded-xl border border-green-200 bg-green-50 dark:bg-green-950/30 dark:border-green-800/30 p-4 flex items-center gap-3">
          <div className="h-8 w-8 rounded-full bg-green-100 dark:bg-green-900/50 flex items-center justify-center shrink-0">
            <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
          </div>
          <div>
            <p className="font-medium text-green-800 dark:text-green-200 text-sm">
              {destination === "local_workbook"
                ? "Invoice appended to your workbook!"
                : isCloud
                ? `Invoice appended to ${appendResult?.destination}!`
                : "Your Excel file is ready!"}
            </p>
            <p className="text-xs text-green-600 dark:text-green-400 mt-0.5">
              {isCloud && appendResult
                ? `Added to sheet "${appendResult.sheet}" at row ${appendResult.row}.`
                : destination === "local_workbook"
                ? "The updated workbook is ready to download."
                : "Click below to download your extracted data."}
            </p>
          </div>
        </div>

        {isCloud && appendResult?.web_url ? (
          <Button
            onClick={() => window.open(appendResult.web_url, "_blank")}
            className="w-full h-12 text-base gradient-primary border-0 shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all duration-300"
          >
            <ExternalLink className="mr-2 h-5 w-5" />
            Open in {appendResult.destination}
          </Button>
        ) : (
          <Button
            onClick={handleDownload}
            className="w-full h-12 text-base gradient-primary border-0 shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all duration-300"
          >
            <Download className="mr-2 h-5 w-5" />
            Download {filename || "Excel File"}
          </Button>
        )}

        <Button
          variant="outline"
          onClick={handleReset}
          className="w-full border-2"
        >
          Save to a different destination
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-4 animate-fade-in-up">
      {/* Destination selector */}
      <div>
        <p className="text-sm font-medium mb-3">
          Where should this invoice be saved?
        </p>
        <div className="space-y-2">
          {destinationOptions.map((dest) => (
            <button
              key={dest.id}
              onClick={() => handleSelectDestination(dest.id)}
              disabled={!dest.available}

              className={`w-full flex items-start gap-3 p-3.5 rounded-xl border text-left transition-all duration-200 ${
                destination === dest.id && dest.available
                  ? "border-primary bg-primary/5 ring-1 ring-primary/30"
                  : dest.available
                  ? "border-border hover:border-primary/40 hover:bg-muted/30"
                  : "border-dashed border-border/50 opacity-60 cursor-not-allowed"
              }`}
            >
              <div
                className={`h-9 w-9 rounded-lg flex items-center justify-center shrink-0 ${
                  destination === dest.id && dest.available
                    ? "gradient-primary text-primary-foreground"
                    : "bg-muted text-muted-foreground"
                }`}
              >
                {dest.icon}
              </div>
              <div className="flex-1">
                <p className="font-medium text-sm">{dest.label}</p>
                <p className="text-xs text-muted-foreground mt-0.5">
                  {dest.description}
                </p>
              </div>
              {dest.available && (
                <div
                  className={`h-4 w-4 rounded-full border-2 mt-1 shrink-0 ${
                    destination === dest.id
                      ? "border-primary bg-primary"
                      : "border-muted-foreground/40"
                  }`}
                />
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Local workbook file picker */}
      {destination === "local_workbook" && (
        <div className="rounded-xl border bg-gradient-to-br from-muted/50 to-background p-5 animate-fade-in-up">
          <div className="flex items-center gap-2.5 mb-3">
            <div className="h-8 w-8 rounded-lg gradient-primary flex items-center justify-center shadow-sm shadow-primary/20">
              <FileSpreadsheet className="h-4 w-4 text-primary-foreground" />
            </div>
            <div>
              <p className="text-sm font-medium">Select your vendor workbook</p>
              <p className="text-xs text-muted-foreground mt-0.5">
                The invoice will be appended as a new row to this workbook.
              </p>
            </div>
          </div>

          {!workbookFile ? (
            <button
              onClick={() => workbookInputRef.current?.click()}
              className="w-full flex flex-col items-center justify-center py-6 border-2 border-dashed rounded-lg hover:border-primary/50 hover:bg-muted/30 transition-colors"
            >
              <Upload className="h-6 w-6 text-muted-foreground mb-2" />
              <p className="text-sm font-medium">
                Click to choose an .xlsx file
              </p>
              <p className="text-xs text-muted-foreground mt-1">
                Your existing vendor workbook
              </p>
            </button>
          ) : (
            <div className="flex items-center justify-between rounded-lg border bg-background p-3">
              <div className="flex items-center gap-3 min-w-0">
                <div className="h-9 w-9 rounded-lg bg-green-100 dark:bg-green-900/50 flex items-center justify-center shrink-0">
                  <FileSpreadsheet className="h-4 w-4 text-green-600 dark:text-green-400" />
                </div>
                <div className="min-w-0">
                  <p className="font-medium text-sm truncate">
                    {workbookFile.name}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {(workbookFile.size / 1024).toFixed(1)} KB
                  </p>
                </div>
              </div>
              <button
                onClick={() => setWorkbookFile(null)}
                className="h-8 w-8 rounded-full hover:bg-muted flex items-center justify-center shrink-0"
                title="Remove file"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          )}

          <input
            ref={workbookInputRef}
            type="file"
            accept=".xlsx"
            onChange={(e) => {
              if (e.target.files && e.target.files[0]) {
                handleWorkbookFile(e.target.files[0]);
              }
            }}
            className="hidden"
          />
        </div>
      )}

      {/* Cloud destination (Microsoft / Google) */}
      {isCloud && provider && (
        <div className="rounded-xl border bg-gradient-to-br from-muted/50 to-background p-5 animate-fade-in-up">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2.5">
              <div className="h-8 w-8 rounded-lg gradient-primary flex items-center justify-center shadow-sm shadow-primary/20">
                {provider === "microsoft" ? (
                  <Cloud className="h-4 w-4 text-primary-foreground" />
                ) : (
                  <Table className="h-4 w-4 text-primary-foreground" />
                )}
              </div>
              <div>
                <p className="text-sm font-medium">
                  {provider === "microsoft"
                    ? "Microsoft Excel Online"
                    : "Google Sheets"}
                </p>
                <p className="text-xs text-muted-foreground mt-0.5">
                  {isConnected
                    ? "Your account is connected."
                    : "Connect your account to append this invoice."}
                </p>
              </div>
            </div>
            {isConnected ? (
              <span className="inline-flex items-center gap-1 text-[10px] font-medium text-green-600 dark:text-green-400 bg-green-100 dark:bg-green-900/50 rounded-full px-2 py-0.5">
                <Plug className="h-2.5 w-2.5" />
                Connected
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 text-[10px] font-medium text-muted-foreground bg-muted/50 rounded-full px-2 py-0.5">
                <Unplug className="h-2.5 w-2.5" />
                Not connected
              </span>
            )}
          </div>

          {!isConnected ? (
            <div className="space-y-3">
              <Button
                onClick={() => handleConnect(provider)}
                disabled={connecting === provider}
                variant="outline"
                className="w-full border-2"
              >
                {connecting === provider ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Opening authorization...
                  </>
                ) : (
                  <>
                    <Plug className="mr-2 h-4 w-4" />
                    Connect {provider === "microsoft" ? "Microsoft" : "Google"}{" "}
                    account
                  </>
                )}
              </Button>
              <p className="text-xs text-muted-foreground text-center">
                You'll be redirected to authorize access to your{" "}
                {provider === "microsoft" ? "Microsoft" : "Google"} account.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {/* Connected account summary */}
              <div className="rounded-lg border bg-background p-3 flex items-center gap-3">
                <div className="h-9 w-9 rounded-full bg-muted flex items-center justify-center shrink-0">
                  <UserRound className="h-4 w-4 text-muted-foreground" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-xs text-muted-foreground">
                    Connected as
                  </p>
                  <p className="font-medium text-sm truncate">
                    {accountInfo[provider]?.account_email || userEmail}
                  </p>
                  {accountInfo[provider]?.account_name && (
                    <p className="text-xs text-muted-foreground truncate">
                      {accountInfo[provider].account_name}
                    </p>
                  )}
                </div>
                <CheckCircle2 className="h-4 w-4 text-green-500 shrink-0" />
              </div>

              <Button
                onClick={() => handleLoadDestinations(provider)}
                disabled={loadingDestinations}
                variant="outline"
                className="w-full border-2"
              >
                {loadingDestinations ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Loading...
                  </>
                ) : (
                  <>
                    <RefreshCw className="mr-2 h-4 w-4" />
                    {destinations.length > 0
                      ? "Refresh workbooks"
                      : "Load my workbooks"}
                  </>
                )}
              </Button>

              {/* Option to connect a different account */}
              <button
                onClick={() => handleConnect(provider)}
                disabled={connecting === provider}
                className="w-full text-xs text-muted-foreground hover:text-foreground underline underline-offset-2 transition-colors"
              >
                {connecting === provider
                  ? "Opening authorization..."
                  : "Connect a different account"}
              </button>


              {destinations.length > 0 && (
                <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
                  {destinations.map((item) => (
                    <button
                      key={item.id}
                      onClick={() => setSelectedDestination(item.id)}
                      className={`w-full flex items-center gap-3 p-3 rounded-lg border text-left transition-all duration-200 ${
                        selectedDestination === item.id
                          ? "border-primary bg-primary/5 ring-1 ring-primary/30"
                          : "border-border hover:border-primary/40 hover:bg-muted/30"
                      }`}
                    >
                      <div className="h-8 w-8 rounded-lg bg-muted flex items-center justify-center shrink-0">
                        {provider === "microsoft" ? (
                          <FileSpreadsheet className="h-4 w-4 text-muted-foreground" />
                        ) : (
                          <Table className="h-4 w-4 text-muted-foreground" />
                        )}
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-sm truncate">
                          {item.name}
                        </p>
                        <p className="text-xs text-muted-foreground">
                          {provider === "microsoft"
                            ? "Excel Workbook"
                            : "Google Sheet"}
                        </p>
                      </div>
                      <div
                        className={`h-4 w-4 rounded-full border-2 shrink-0 ${
                          selectedDestination === item.id
                            ? "border-primary bg-primary"
                            : "border-muted-foreground/40"
                        }`}
                      />
                    </button>
                  ))}
                </div>
              )}

              {destinations.length === 0 && !loadingDestinations && (
                <p className="text-xs text-muted-foreground text-center">
                  No workbooks found. Click "Load my workbooks" to refresh.
                </p>
              )}
            </div>
          )}
        </div>
      )}

      {error && (
        <p className="text-xs text-red-500 flex items-center gap-1.5">
          <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
          {error}
        </p>
      )}

      <Button
        onClick={handleAppend}
        disabled={isProcessing}
        className="w-full h-12 text-base gradient-primary border-0 shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 transition-all duration-300"
      >
        {isProcessing ? (
          <>
            <Loader2 className="mr-2 h-5 w-5 animate-spin" />
            {destination === "local_workbook"
              ? "Appending to workbook..."
              : isCloud
              ? "Appending to cloud..."
              : "Generating Excel..."}
          </>
        ) : (
          <>
            {destination === "local_workbook" ? (
              <>
                <FileSpreadsheet className="mr-2 h-5 w-5" />
                Append to Workbook
              </>
            ) : isCloud ? (
              <>
                {provider === "microsoft" ? (
                  <Cloud className="mr-2 h-5 w-5" />
                ) : (
                  <Table className="mr-2 h-5 w-5" />
                )}
                Append to {provider === "microsoft" ? "Excel" : "Sheets"}
              </>
            ) : (
              <>
                <Download className="mr-2 h-5 w-5" />
                Download Excel
              </>
            )}
          </>
        )}
      </Button>

      <p className="text-xs text-center text-muted-foreground">
        Your data is processed in memory and never permanently stored.
      </p>

      {/* Sign-in modal — shown when a user tries to save to a cloud
          destination without being signed in. */}
      <SignInModal
        open={showSignIn}
        onClose={() => {
          setShowSignIn(false);
          setPendingProvider(null);
        }}
        onSuccess={handleSignInSuccess}
      />
    </div>
  );
}


