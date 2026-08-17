import type { Metadata } from "next";

export const metadata: Metadata = { title: "About — GrabMedia" };

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-16 sm:py-24">
      <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">About GrabMedia</h1>
      <div className="mt-6 space-y-4 text-muted-foreground">
        <p>
          GrabMedia is a simple tool for saving public videos and audio you already
          have the right to download — your own uploads, Creative Commons content,
          or anything else a source platform makes freely and publicly accessible.
        </p>
        <p>
          Under the hood, GrabMedia analyzes a pasted URL, detects the source
          platform, lists the formats that are actually available, and processes
          your chosen format into a clean download — nothing more.
        </p>
        <p>
          We don&apos;t bypass logins, paywalls, DRM, or any other access control, and
          we don&apos;t ask for or store your platform passwords, cookies, or
          authentication tokens. Every file we process is deleted automatically
          after a short period — we&apos;re not in the business of storing your media.
        </p>
        <p>
          It&apos;s built with a Next.js frontend and a FastAPI backend powered by
          yt-dlp and FFmpeg, with real-time progress reporting so you always know
          exactly where your download stands.
        </p>
      </div>
    </div>
  );
}
