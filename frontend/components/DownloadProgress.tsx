"use client";

import { motion } from "framer-motion";
import { formatBytes, type JobStatusResponse } from "@/lib/api";
import { Card } from "@/components/ui/card";

export function DownloadProgress({ job }: { job: JobStatusResponse }) {
  const label = job.status === "queued" ? "Queued…" : "Downloading…";

  return (
    <Card className="p-6">
      <div className="flex items-center justify-between">
        <p className="text-sm font-semibold text-foreground">{label}</p>
        <p className="text-sm font-medium text-muted-foreground">{job.progress}%</p>
      </div>

      <div className="mt-3 h-2.5 w-full overflow-hidden rounded-full bg-secondary">
        <motion.div
          className="h-full rounded-full bg-primary"
          initial={{ width: 0 }}
          animate={{ width: `${job.progress}%` }}
          transition={{ duration: 0.3, ease: "easeOut" }}
        />
      </div>

      <div className="mt-3 flex flex-wrap justify-between gap-2 text-xs text-muted-foreground">
        <span>{job.filesize ? formatBytes(job.filesize) : "Calculating size…"}</span>
        <span className="flex gap-3">
          {job.speed && <span>Speed: {job.speed}</span>}
          {job.eta && <span>ETA: {job.eta}</span>}
        </span>
      </div>
    </Card>
  );
}
