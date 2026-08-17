"use client";

import * as React from "react";
import { Link2, Loader2, X, ArrowRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { looksLikeUrl } from "@/lib/api";
import { Button } from "@/components/ui/button";

interface UrlInputProps {
  onSubmit: (url: string) => void;
  loading?: boolean;
}

export function UrlInput({ onSubmit, loading = false }: UrlInputProps) {
  const [value, setValue] = React.useState("");
  const [touched, setTouched] = React.useState(false);

  const isEmpty = value.trim().length === 0;
  const isValid = !isEmpty && looksLikeUrl(value);
  const showError = touched && !isEmpty && !isValid;

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setTouched(true);
    if (!isValid || loading) return;
    onSubmit(value.trim());
  }

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div
        className={cn(
          "flex flex-col gap-2 rounded-2xl border bg-card p-2 shadow-lg shadow-black/[0.04] transition-colors sm:flex-row sm:items-center",
          showError ? "border-destructive" : "border-border focus-within:border-primary/60"
        )}
      >
        <div className="flex flex-1 items-center gap-2 px-3 py-2">
          <Link2 className="h-5 w-5 shrink-0 text-muted-foreground" />
          <input
            type="text"
            inputMode="url"
            autoComplete="off"
            autoCorrect="off"
            autoCapitalize="off"
            spellCheck={false}
            placeholder="Paste video or media URL"
            value={value}
            disabled={loading}
            onChange={(e) => setValue(e.target.value)}
            onBlur={() => setTouched(true)}
            aria-invalid={showError}
            aria-describedby={showError ? "url-error" : undefined}
            className="w-full min-w-0 bg-transparent text-base text-foreground placeholder:text-muted-foreground focus:outline-none"
          />
          {!isEmpty && !loading && (
            <button
              type="button"
              onClick={() => setValue("")}
              aria-label="Clear URL"
              className="shrink-0 text-muted-foreground hover:text-foreground"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>
        <Button
          type="submit"
          size="lg"
          disabled={loading || (touched && !isValid)}
          className="w-full shrink-0 sm:w-auto"
        >
          {loading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Analyzing
            </>
          ) : (
            <>
              Download
              <ArrowRight className="h-4 w-4" />
            </>
          )}
        </Button>
      </div>
      {showError && (
        <p id="url-error" className="mt-2 px-1 text-sm text-destructive">
          Please paste a valid http(s) URL.
        </p>
      )}
    </form>
  );
}
