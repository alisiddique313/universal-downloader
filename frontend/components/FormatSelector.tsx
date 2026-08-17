"use client";

import * as React from "react";
import { Check, Music2, Video as VideoIcon } from "lucide-react";
import { cn } from "@/lib/utils";
import { formatBytes, type FormatInfo } from "@/lib/api";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";

interface FormatSelectorProps {
  formats: FormatInfo[];
  onDownload: (selection: { type: "video" | "audio"; format: string; quality?: string }) => void;
  submitting?: boolean;
}

export function FormatSelector({ formats, onDownload, submitting = false }: FormatSelectorProps) {
  const videoFormats = formats.filter((f) => f.type === "video");
  const audioFormats = formats.filter((f) => f.type === "audio");

  const [tab, setTab] = React.useState<"video" | "audio">(
    videoFormats.length > 0 ? "video" : "audio"
  );
  const [selectedVideo, setSelectedVideo] = React.useState<string>(
    videoFormats[0]?.label ?? "best"
  );
  const [selectedAudioQuality, setSelectedAudioQuality] = React.useState<string>("192");

  const audioQualityOptions = [
    { label: "Best Audio", value: "0" },
    { label: "MP3 — 320 kbps", value: "320" },
    { label: "MP3 — 256 kbps", value: "256" },
    { label: "MP3 — 192 kbps", value: "192" },
    { label: "MP3 — 128 kbps", value: "128" },
  ];

  function handleDownloadClick() {
    if (tab === "video") {
      onDownload({ type: "video", format: selectedVideo || "best" });
    } else {
      onDownload({ type: "audio", format: "mp3", quality: selectedAudioQuality });
    }
  }

  return (
    <div className="flex flex-col gap-5">
      <Tabs value={tab} onValueChange={(v) => setTab(v as "video" | "audio")}>
        <TabsList>
          <TabsTrigger value="video" disabled={videoFormats.length === 0}>
            <VideoIcon className="h-4 w-4" />
            Video
          </TabsTrigger>
          <TabsTrigger value="audio">
            <Music2 className="h-4 w-4" />
            Audio
          </TabsTrigger>
        </TabsList>

        <TabsContent value="video">
          {videoFormats.length === 0 ? (
            <p className="py-6 text-sm text-muted-foreground">
              No video formats are available for this media.
            </p>
          ) : (
            <div className="grid gap-2 sm:grid-cols-2">
              {videoFormats.map((f) => (
                <FormatOption
                  key={`${f.format_id}-${f.label}`}
                  selected={selectedVideo === f.label}
                  onSelect={() => setSelectedVideo(f.label)}
                  title={f.label}
                  meta={[
                    f.ext.toUpperCase(),
                    f.fps ? `${Math.round(f.fps)} FPS` : null,
                    formatBytes(f.filesize_approx) || null,
                  ]
                    .filter(Boolean)
                    .join(" · ")}
                />
              ))}
            </div>
          )}
        </TabsContent>

        <TabsContent value="audio">
          <div className="grid gap-2 sm:grid-cols-2">
            {audioQualityOptions.map((opt) => (
              <FormatOption
                key={opt.value}
                selected={selectedAudioQuality === opt.value}
                onSelect={() => setSelectedAudioQuality(opt.value)}
                title={opt.label}
                meta="MP3"
              />
            ))}
          </div>
          {audioFormats.length > 0 && (
            <p className="mt-3 text-xs text-muted-foreground">
              Source audio detected: {audioFormats[0].ext.toUpperCase()}
              {audioFormats[0].abr ? ` · ~${Math.round(audioFormats[0].abr)} kbps` : ""}
            </p>
          )}
        </TabsContent>
      </Tabs>

      <Button
        size="lg"
        onClick={handleDownloadClick}
        disabled={submitting || (tab === "video" && videoFormats.length === 0)}
        className="w-full sm:w-auto"
      >
        {submitting
          ? "Starting download…"
          : tab === "video"
          ? `Download ${selectedVideo}`
          : "Download MP3"}
      </Button>
    </div>
  );
}

function FormatOption({
  title,
  meta,
  selected,
  onSelect,
}: {
  title: string;
  meta: string;
  selected: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onSelect}
      className={cn(
        "flex items-center justify-between rounded-xl border px-4 py-3 text-left transition-colors",
        selected
          ? "border-primary bg-accent"
          : "border-border bg-card hover:border-primary/40"
      )}
    >
      <div>
        <p className="text-sm font-semibold text-foreground">{title}</p>
        {meta && <p className="text-xs text-muted-foreground">{meta}</p>}
      </div>
      <span
        className={cn(
          "flex h-5 w-5 shrink-0 items-center justify-center rounded-full border",
          selected ? "border-primary bg-primary text-primary-foreground" : "border-border"
        )}
      >
        {selected && <Check className="h-3.5 w-3.5" />}
      </span>
    </button>
  );
}
