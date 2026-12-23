"use client";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import { usePost } from "@/modules/naive-rag/posts/hooks";
import { usePostChunks } from "@/modules/naive-rag/chunking/hooks";
import { ChunkingConfig } from "@/components/chunking/chunking-config";
import { ChunkExplorer } from "@/components/chunking/chunk-explorer";
import { ChunkStatistics } from "@/components/chunking/chunk-statistics";
import { ChunkVisualization } from "@/components/chunking/chunk-visualization";
export default function PostChunksPage() { const params = useParams<{ id: string }>(); const post = usePost(params.id); const [size, setSize] = useState(500); const [overlap, setOverlap] = useState(100); const chunks = usePostChunks(params.id, size, overlap); return <main className="p-8"><Link href={`/modules/naive-rag/posts/${params.id}/edit`} className="text-sm text-cyan-600 dark:text-cyan-400">← Back to post</Link><header className="mt-6 mb-8"><p className="text-sm text-cyan-600 dark:text-cyan-400">Preview only</p><h1 className="mt-2 text-3xl font-semibold text-foreground">Chunk Inspector{post.data ? ` · ${post.data.title}` : ""}</h1><p className="mt-3 text-muted-foreground">Generated from normalized Markdown. No chunks are persisted and indexing metadata is unchanged.</p></header><div className="rounded-xl border border-border bg-card p-5"><ChunkingConfig size={size} overlap={overlap} onSizeChange={setSize} onOverlapChange={setOverlap} /></div>{chunks.isLoading ? <p className="mt-6 text-muted-foreground">Generating chunks...</p> : chunks.error ? <p className="mt-6 text-rose-600">Unable to generate chunks.</p> : chunks.data && <div className="mt-6 space-y-6"><ChunkStatistics statistics={chunks.data.statistics} /><ChunkVisualization chunks={chunks.data.chunks} total={chunks.data.statistics.original_character_count} /><section><h2 className="mb-3 text-lg font-semibold text-foreground">Chunk explorer</h2><ChunkExplorer chunks={chunks.data.chunks} /></section></div>}</main>; }
