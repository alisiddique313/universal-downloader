const PLATFORMS = [
  "YouTube",
  "YouTube Shorts",
  "TikTok",
  "Instagram",
  "Facebook",
  "X / Twitter",
  "Vimeo",
  "Reddit",
  "Dailymotion",
  "SoundCloud",
  "Twitch",
  "Pinterest",
];

export function SupportedPlatforms() {
  return (
    <div className="mx-auto mt-10 max-w-3xl">
      <p className="text-center text-xs font-medium uppercase tracking-wider text-muted-foreground">
        Works with hundreds of publicly accessible sources, including
      </p>
      <div className="mt-4 flex flex-wrap items-center justify-center gap-2">
        {PLATFORMS.map((p) => (
          <span
            key={p}
            className="rounded-full border border-border bg-card px-3.5 py-1.5 text-xs font-medium text-muted-foreground"
          >
            {p}
          </span>
        ))}
        <span className="rounded-full border border-dashed border-border px-3.5 py-1.5 text-xs font-medium text-muted-foreground">
          + many more
        </span>
      </div>
    </div>
  );
}
