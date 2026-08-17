import type { Metadata } from "next";

export const metadata: Metadata = { title: "Terms — GrabMedia" };

export default function TermsPage() {
  return (
    <div className="mx-auto max-w-2xl px-4 py-16 sm:py-24">
      <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Terms of Service</h1>
      <div className="mt-6 space-y-6 text-muted-foreground">
        <section>
          <h2 className="text-lg font-semibold text-foreground">Your responsibility</h2>
          <p className="mt-2">
            You are solely responsible for the content you choose to download
            using this service. You must have the legal right to download any
            media you process — whether because it is your own content, it is
            licensed for redistribution, or the rights holder has otherwise given
            permission.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">Copyright</h2>
          <p className="mt-2">
            You must respect copyright law and the intellectual property rights
            of content creators. This service is not intended to facilitate
            copyright infringement.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">Platform terms</h2>
          <p className="mt-2">
            You must respect the terms of service of the platform the content
            originates from. Some platforms restrict downloading in their own
            terms even where this tool is technically able to process the media —
            it is your responsibility to comply with those terms.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">Prohibited use</h2>
          <p className="mt-2">
            This service must not be used to bypass DRM, authentication,
            paywalls, or any other access controls. It only processes publicly
            accessible media and does not support extracting private or
            restricted content.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold text-foreground">No warranty</h2>
          <p className="mt-2">
            This service is provided &quot;as is&quot; without warranties of any kind. We
            are not responsible for how you use downloaded content.
          </p>
        </section>
      </div>
    </div>
  );
}
