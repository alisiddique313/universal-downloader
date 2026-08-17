import type { Metadata } from "next";
import { ClipboardPaste, ListVideo, DownloadCloud } from "lucide-react";

export const metadata: Metadata = { title: "How It Works — GrabMedia" };

const STEPS = [
  {
    number: "1",
    title: "Paste URL",
    description:
      "Copy a public video or audio link from a supported platform and paste it into the box on the homepage.",
    icon: ClipboardPaste,
  },
  {
    number: "2",
    title: "Choose Video or Audio",
    description:
      "We'll fetch the available formats and quality levels automatically. Pick the resolution or MP3 bitrate that fits your needs.",
    icon: ListVideo,
  },
  {
    number: "3",
    title: "Download",
    description:
      "We process the media and give you a direct download link. Files are removed automatically after a short expiration window.",
    icon: DownloadCloud,
  },
];

export default function HowItWorksPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-16 sm:py-24">
      <h1 className="text-center text-3xl font-bold tracking-tight sm:text-4xl">
        How It Works
      </h1>
      <p className="mx-auto mt-3 max-w-xl text-center text-muted-foreground">
        Three simple steps to get your file.
      </p>

      <div className="mt-14 grid gap-8 sm:grid-cols-3">
        {STEPS.map((step) => (
          <div key={step.number} className="flex flex-col items-center text-center">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-accent text-accent-foreground">
              <step.icon className="h-6 w-6" />
            </div>
            <span className="mt-4 text-sm font-semibold text-primary">{step.number}</span>
            <h2 className="mt-1 text-lg font-semibold">{step.title}</h2>
            <p className="mt-2 text-sm text-muted-foreground">{step.description}</p>
          </div>
        ))}
      </div>

      <div className="mt-16 rounded-2xl border border-border bg-card p-6 text-sm text-muted-foreground">
        <p>
          Please only download content you have permission to download, or that is
          otherwise legally available for downloading. Respect copyright and the
          terms of service of the platform the content comes from. This tool does
          not bypass logins, paywalls, DRM, or any other access controls — it only
          works with publicly accessible media.
        </p>
      </div>
    </div>
  );
}
