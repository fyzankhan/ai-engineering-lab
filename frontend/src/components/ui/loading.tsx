import { LoaderCircle } from "lucide-react";
import { cn } from "@/lib/utils";

export function Spinner({ className, size = 18 }: { className?: string; size?: number }) {
  return <LoaderCircle size={size} className={cn("animate-spin text-primary", className)} aria-hidden="true" />;
}

export function LoadingPanel({ label = "Loading" }: { label?: string }) {
  return <div className="flex min-h-40 flex-col items-center justify-center gap-3 rounded-xl border border-slate-800 bg-slate-900/50 text-sm text-slate-400" role="status" aria-live="polite"><Spinner size={22} /><span>{label}…</span></div>;
}

export function CardSkeleton({ count = 3 }: { count?: number }) {
  return <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3" role="status" aria-label="Loading content">{Array.from({ length: count }, (_, index) => <div key={index} className="animate-pulse rounded-xl border border-slate-800 bg-slate-900/60 p-6"><div className="h-3 w-20 rounded bg-slate-800" /><div className="mt-5 h-6 w-3/4 rounded bg-slate-800" /><div className="mt-4 h-3 w-1/3 rounded bg-slate-800" /><div className="mt-6 h-12 rounded bg-slate-800" /><div className="mt-6 h-4 w-24 rounded bg-slate-800" /></div>)}</div>;
}

