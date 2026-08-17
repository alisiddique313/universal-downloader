"use client";

// eslint-disable-next-line @next/next/no-img-element
import * as React from "react";
import { motion } from "framer-motion";
import { CheckCircle2, DownloadCloud, RotateCcw } from "lucide-react";
import type { InfoResponse, JobStatusResponse } from "@/lib/api";
import { formatBytes, getFileUrl } from "@/lib/api";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

interface DownloadResultProps {
  job: JobStatusResponse;
  info: InfoResponse | null;
  mediaType: "video" | "audio";
  onReset: () => void;
}

export function DownloadResult({ job, info, mediaType, onReset }: DownloadResultProps) {
  const fileUrl = getFileUrl(job.job_id);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="p-6 text-center sm:p-8">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-success/10 text-success">
          <CheckCircle2 className="h-7 w-7" />
        </div>
        <h2 className="mt-4 text-xl font-semibold">Download Ready</h2>

        {info?.thumbnail && mediaType === "video" && (
          <div className="mx-auto mt-4 aspect-video w-full max-w-sm overflow-hidden rounded-xl bg-secondary">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={info.thumbnail} alt={info.title} className="h-full w-full object-cover" />
          </div>
        )}

        <p className="mt-4 line-clamp-2 text-base font-medium text-foreground">
          {info?.title ?? job.filename}
        </p>
        <p className="mt-1 text-sm text-muted-foreground">
          {mediaType === "video" ? "MP4" : "MP3"}
          {job.filesize ? ` · ${formatBytes(job.filesize)}` : ""}
        </p>

        <div className="mt-6 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <Button asChild size="lg">
            <a href={fileUrl} download={job.filename ?? undefined}>
              <DownloadCloud className="h-4 w-4" />
              Download {mediaType === "video" ? "File" : "MP3"}
            </a>
          </Button>
          <Button variant="outline" size="lg" onClick={onReset}>
            <RotateCcw className="h-4 w-4" />
            Start Another Download
          </Button>
        </div>
      </Card>
    </motion.div>
  );
}
