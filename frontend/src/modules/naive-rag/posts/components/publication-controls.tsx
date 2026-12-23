"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { usePostMutations } from "@/modules/naive-rag/posts/hooks";
import type { Post } from "@/modules/naive-rag/posts/types";

export function PublicationControls({ post, onChanged }: { post: Post; onChanged: (message: string) => void }) {
  const [open, setOpen] = useState(false); const mutations = usePostMutations(); const published = post.status === "published"; const submit = () => { const mutation = published ? mutations.unpublish : mutations.publish; mutation.mutate(post.id, { onSuccess: () => { setOpen(false); onChanged(published ? "Post unpublished." : "Post published."); } }); }; const error = mutations.publish.error ?? mutations.unpublish.error;
  return <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5"><div className="flex flex-wrap items-center justify-between gap-4"><div><p className="text-xs uppercase tracking-wider text-slate-500">Publication</p><p className={published ? "mt-2 text-emerald-300" : "mt-2 text-amber-300"}>{published ? "Published" : "Draft"}</p>{post.published_at && <p className="mt-1 text-xs text-slate-500">Published {new Date(post.published_at).toLocaleString()}</p>}</div><Button variant="outline" onClick={() => setOpen(true)}>{published ? "Unpublish" : "Publish"}</Button></div>{error && <p className="mt-3 text-sm text-rose-300">{error.message}</p>}<Dialog open={open} title={published ? "Unpublish post" : "Publish post"} onClose={() => setOpen(false)}><p className="text-sm text-slate-300">{published ? "Remove this post from the public blog?" : "Make this post visible on the public blog?"}</p><div className="mt-6 flex justify-end gap-3"><Button variant="outline" onClick={() => setOpen(false)}>Cancel</Button><Button onClick={submit} disabled={mutations.publish.isPending || mutations.unpublish.isPending}>{published ? "Unpublish" : "Publish"}</Button></div></Dialog></div>;
}

