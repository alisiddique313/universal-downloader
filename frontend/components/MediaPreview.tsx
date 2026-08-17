"use client";

// eslint-disable-next-line @next/next/no-img-element
import * as React from "react";
import { Clock, Film, User } from "lucide-react";
import { motion } from "framer-motion";
import type { InfoResponse } from "@/lib/api";
import { formatDuration } from "@/lib/api";
import { Card } from "@/components/ui/card";

export function MediaPreview({ info }: { info: InfoResponse }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      <Card className="overflow-hidden">
        <div className="flex flex-col sm:flex-row">
          <div className="relative aspect-video w-full shrink-0 overflow-hidden bg-secondary sm:aspect-square sm:w-56">
            {info.thumbnail ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={info.thumbnail}
                alt={info.title}
                className="h-full w-full object-cover"
              />
            ) : (
              <div className="flex h-full w-full items-center justify-center text-muted-foreground">
                <Film className="h-10 w-10" />
              </div>
            )}
            {info.duration ? (
              <span className="absolute bottom-2 right-2 rounded-md bg-black/70 px-2 py-0.5 text-xs font-medium text-white">
                {formatDuration(info.duration)}
              </span>
            ) : null}
          </div>

          <div className="flex flex-1 flex-col justify-center gap-2 p-5">
            <span className="w-fit rounded-full bg-accent px-3 py-1 text-xs font-medium text-accent-foreground">
              {info.platform}
            </span>
            <h2 className="line-clamp-2 text-lg font-semibold leading-snug">{info.title}</h2>
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-muted-foreground">
              {info.uploader && (
                <span className="flex items-center gap-1.5">
                  <User className="h-3.5 w-3.5" />
                  {info.uploader}
                </span>
              )}
              {info.duration ? (
                <span className="flex items-center gap-1.5">
                  <Clock className="h-3.5 w-3.5" />
                  {formatDuration(info.duration)}
                </span>
              ) : null}
            </div>
          </div>
        </div>
      </Card>
    </motion.div>
  );
}
