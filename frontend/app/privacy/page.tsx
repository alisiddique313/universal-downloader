import type { Metadata } from "next";

export const metadata: Metadata = { title: "Privacy — GrabMedia" };

export default function PrivacyPage() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-16 sm:py-24">
      <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Privacy Policy</h1>
      <div className="mt-6 space-y-6 text-muted-foreground">
        <section>
          <h2 className="text-lg font-semibold text-foreground">How URLs are used</h2>
          <p className="mt-2">
            URLs you submit are used only to fetch metadata and process your
            requested download. We do not use submitted URLs for any purpose
            beyond fulfilling your download request.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">Temporary files</h2>
          <p className="mt-2">
            Downloaded and converted files are stored temporarily on our servers
            solely so you can retrieve them, and are automatically deleted after a
            short expiration window (30 minutes by default). We do not keep a
            permanent archive of any media you download.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">Personal information</h2>
          <p className="mt-2">
            GrabMedia does not require an account and does not collect
            unnecessary personal information. We do not request or store
            platform passwords, authentication tokens, or cookies.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">Basic operational data</h2>
          <p className="mt-2">
            Like most web services, our servers may log basic technical
            information (such as IP address and timestamps) for security purposes
            like rate limiting and abuse prevention. This data is not sold or
            shared with third parties.
          </p>
        </section>
      </div>
    </div>
  );
}
