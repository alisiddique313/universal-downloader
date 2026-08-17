import Link from "next/link";

export function Footer() {
  return (
    <footer className="border-t border-border/70 py-10">
      <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4">
        <p className="mx-auto max-w-2xl text-center text-xs text-muted-foreground">
          Only download content you have permission to download or content that is
          otherwise legally available for downloading. Respect copyright and the
          terms of the source platform.
        </p>
        <div className="flex flex-col items-center gap-4 text-center sm:flex-row sm:justify-between sm:text-left">
          <p className="text-sm text-muted-foreground">
            &copy; {new Date().getFullYear()} GrabMedia.
          </p>
          <div className="flex items-center gap-4 text-sm text-muted-foreground">
            <Link href="/privacy" className="hover:text-foreground">
              Privacy
            </Link>
            <Link href="/terms" className="hover:text-foreground">
              Terms
            </Link>
            <Link href="/how-it-works" className="hover:text-foreground">
              How It Works
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
