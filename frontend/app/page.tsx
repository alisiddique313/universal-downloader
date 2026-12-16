"use client";

import * as React from "react";
import { motion } from "framer-motion";
import { Gauge, ShieldCheck, Sparkles } from "lucide-react";

import {
  ApiError,
  cancelDownload,
  fetchMediaInfo,
  getJobStatus,
  startDownload,
  type InfoResponse,
  type JobStatusResponse,
  type MediaType,
} from "@/lib/api";
import { UrlInput } from "@/components/UrlInput";
import { MediaPreview } from "@/components/MediaPreview";
import { FormatSelector } from "@/components/FormatSelector";
import { DownloadProgress } from "@/components/DownloadProgress";
import { DownloadResult } from "@/components/DownloadResult";
import { SupportedPlatforms } from "@/components/SupportedPlatforms";
import { Skeleton } from "@/components/ui/skeleton";
import { Card } from "@/components/ui/card";
import { useToast } from "@/components/ui/toast";

type Stage = "idle" | "analyzing" | "ready" | "downloading" | "completed";

export default function Home() {
  const { toast } = useToast();

  const [stage, setStage] = React.useState<Stage>("idle");
  const [info, setInfo] = React.useState<InfoResponse | null>(null);
  const [analyzedUrl, setAnalyzedUrl] = React.useState("");
  const [job, setJob] = React.useState<JobStatusResponse | null>(null);
  const [mediaType, setMediaType] = React.useState<MediaType>("video");
  const [submitting, setSubmitting] = React.useState(false);

  const pollRef = React.useRef<ReturnType<typeof setInterval> | null>(null);

  React.useEffect(() => {
    return () => {
      if (pollRef.current) clearInterval(pollRef.current);
    };
  }, []);

  async function handleAnalyze(url: string) {
    setStage("analyzing");
    setInfo(null);
    setJob(null);
    try {
      const result = await fetchMediaInfo(url);
      setInfo(result);
      setAnalyzedUrl(url);
      setStage("ready");
    } catch (err) {
      const message =
        err instanceof ApiError
          ? err.message
          : "Unable to process this media. It may be private, unavailable, unsupported, or temporarily inaccessible.";
      toast({ title: "Couldn't analyze this URL", description: message, variant: "error" });
      setStage("idle");
    }
  }

  async function handleDownload(
    url: string,
    selection: { type: MediaType; format: string; quality?: string }
  ) {
    setSubmitting(true);
    setMediaType(selection.type);
    try {
      const res = await startDownload({ url, ...selection });
      setJob({ job_id: res.job_id, status: "queued", progress: 0 });
      setStage("downloading");
      beginPolling(res.job_id);
    } catch (err) {
      const message =
        err instanceof ApiError ? err.message : "Unable to start the download. Please try again.";
      toast({ title: "Download failed to start", description: message, variant: "error" });
    } finally {
      setSubmitting(false);
    }
  }

  function beginPolling(jobId: string) {
    if (pollRef.current) clearInterval(pollRef.current);
    pollRef.current = setInterval(async () => {
      try {
        const status = await getJobStatus(jobId);
        setJob(status);

        if (status.status === "completed") {
          if (pollRef.current) clearInterval(pollRef.current);
          setStage("completed");
        } else if (status.status === "failed" || status.status === "expired") {
          if (pollRef.current) clearInterval(pollRef.current);
          toast({
            title: "Download failed",
            description: status.error ?? "Something went wrong while processing your file.",
            variant: "error",
          });
          setStage("ready");
        }
      } catch {
        // transient network hiccup during polling — keep trying until next tick
      }
    }, 1200);
  }

  function handleReset() {
    if (job && (job.status === "queued" || job.status === "processing")) {
      cancelDownload(job.job_id).catch(() => {});
    }
    if (pollRef.current) clearInterval(pollRef.current);
    setStage("idle");
    setInfo(null);
    setAnalyzedUrl("");
    setJob(null);
  }

  return (
    <div className="gradient-mesh">
      <section className="mx-auto max-w-3xl px-4 pb-10 pt-16 text-center sm:pt-24">
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
        >
          <span className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-3.5 py-1.5 text-xs font-medium text-muted-foreground">
            <Sparkles className="h-3.5 w-3.5 text-primary" />
            Fast, private, no sign-up required
          </span>
          <h1 className="mt-5 text-4xl font-bold tracking-tight sm:text-5xl">
            Download Videos &amp; Audio
          </h1>
          <p className="mx-auto mt-4 max-w-xl text-balance text-base text-muted-foreground sm:text-lg">
            Download your favorite public videos and audio in high quality from
            supported platforms.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.1 }}
          className="mt-8"
        >
          <UrlInput
            loading={stage === "analyzing"}
            onSubmit={(url) => {
              handleAnalyze(url);
            }}
          />
        </motion.div>

        <div className="mt-5 flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-sm text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <Gauge className="h-4 w-4" /> Fast Downloads
          </span>
          <span className="flex items-center gap-1.5">
            <Sparkles className="h-4 w-4" /> Multiple Formats
          </span>
          <span className="flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4" /> Easy to Use
          </span>
        </div>

        {stage === "idle" && <SupportedPlatforms />}
      </section>

      <section className="mx-auto max-w-2xl px-4 pb-24">
        {stage === "analyzing" && (
          <Card className="overflow-hidden">
            <div className="flex flex-col gap-4 p-5 sm:flex-row">
              <Skeleton className="aspect-video w-full shrink-0 sm:aspect-square sm:w-56" />
              <div className="flex flex-1 flex-col justify-center gap-3">
                <Skeleton className="h-4 w-20 rounded-full" />
                <Skeleton className="h-5 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
            </div>
          </Card>
        )}

        {stage === "ready" && info && (
          <div className="flex flex-col gap-6">
            <MediaPreview info={info} />
            <Card className="p-5 sm:p-6">
              <FormatSelector
                key={analyzedUrl}
                formats={info.formats}
                submitting={submitting}
                onDownload={(selection) => handleDownload(analyzedUrl, selection)}
              />
            </Card>
          </div>
        )}

        {stage === "downloading" && job && <DownloadProgress job={job} />}

        {stage === "completed" && job && (
          <DownloadResult job={job} info={info} mediaType={mediaType} onReset={handleReset} />
        )}
      </section>
    </div>
  );
}
