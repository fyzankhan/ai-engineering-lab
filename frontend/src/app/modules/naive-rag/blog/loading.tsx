import { CardSkeleton } from "@/components/ui/loading";

export default function Loading() { return <div className="mx-auto max-w-6xl p-8"><div className="mb-10 animate-pulse"><div className="h-4 w-24 rounded bg-slate-800" /><div className="mt-5 h-10 w-64 rounded bg-slate-800" /><div className="mt-4 h-4 w-80 rounded bg-slate-800" /></div><CardSkeleton count={6} /></div>; }

