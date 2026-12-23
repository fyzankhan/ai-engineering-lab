/* eslint-disable @typescript-eslint/no-unused-vars */
"use client";

import Link from "next/link";
import { useState } from "react";
import { Plus, Pencil, Trash2 } from "lucide-react";
import { ApiError } from "@/lib/api/client";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useCategories } from "@/modules/naive-rag/categories/hooks";
import { usePostMutations, usePosts } from "@/modules/naive-rag/posts/hooks";
import type { Post } from "@/modules/naive-rag/posts/types";

const PAGE_SIZE = 10;
const date = (value: string) => new Date(value).toLocaleDateString();

export default function PostsPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [term, setTerm] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [status, setStatus] = useState("");
  const [postToDelete, setPostToDelete] = useState<Post>();
  const [lifecyclePost, setLifecyclePost] = useState<Post>();
  const [notice, setNotice] = useState<string>();
  const posts = usePosts(page, PAGE_SIZE, term, categoryId, status);
  const categories = useCategories(1, 100, "");
  const mutations = usePostMutations();
  const error = (posts.error ??
    mutations.remove.error ??
    mutations.publish.error ??
    mutations.unpublish.error) as ApiError | null;
  const applyFilters = () => {
    setPage(1);
    setTerm(search);
  };
  const remove = () => {
    if (!postToDelete) return;
    mutations.remove.mutate(postToDelete.id, {
      onSuccess: () => setNotice("Post deleted."),
      onError: (reason) => setNotice(reason.message),
      onSettled: () => setPostToDelete(undefined),
    });
  };
  const changePublication = () => {
    if (!lifecyclePost) return;
    const mutation =
      lifecyclePost.status === "published"
        ? mutations.unpublish
        : mutations.publish;
    mutation.mutate(lifecyclePost.id, {
      onSuccess: () => {
        setNotice(
          lifecyclePost.status === "published"
            ? "Post unpublished."
            : "Post published.",
        );
        setLifecyclePost(undefined);
      },
      onError: (reason) => setNotice(reason.message),
    });
  };
  const totalPages = posts.data
    ? Math.max(1, Math.ceil(posts.data.total / PAGE_SIZE))
    : 1;
  return (
    <div className="p-8">
      <div className="mb-8 flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link href="/modules/naive-rag" className="text-sm text-cyan-400">
            ← Module 01
          </Link>
          <h1 className="mt-3 text-3xl font-semibold">Posts</h1>
          <p className="mt-2 text-slate-400">
            Manage Markdown articles for the Naive RAG corpus.
          </p>
        </div>
        <Link href="/modules/naive-rag/posts/create">
          <Button>
            <Plus size={16} className="mr-2" /> New post
          </Button>
        </Link>
      </div>
      {notice && (
        <div className="mb-4 rounded-md border border-amber-800 bg-amber-950/40 p-3 text-sm text-amber-200">
          {notice}
        </div>
      )}
      {error && (
        <div className="mb-4 rounded-md border border-rose-800 bg-rose-950/40 p-3 text-sm text-rose-200">
          {error.message}
        </div>
      )}
      <div className="mb-4 grid gap-3 md:grid-cols-[1fr_180px_150px_auto]">
        <Input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") applyFilters();
          }}
          placeholder="Search title…"
          aria-label="Search posts by title"
        />
        <Select
          value={categoryId}
          onChange={(event) => {
            setPage(1);
            setCategoryId(event.target.value);
          }}
          aria-label="Filter by category"
        >
          <option value="">All categories</option>
          {categories.data?.items.map((category) => (
            <option key={category.id} value={category.id}>
              {category.name}
            </option>
          ))}
        </Select>
        <Select
          value={status}
          onChange={(event) => {
            setPage(1);
            setStatus(event.target.value);
          }}
          aria-label="Filter by status"
        >
          <option value="">All statuses</option>
          <option value="draft">Draft</option>
          <option value="published">Published</option>
        </Select>
        <Button variant="outline" onClick={applyFilters}>
          Search
        </Button>
      </div>
      <div className="rounded-xl border border-slate-800 bg-slate-900/60">
        {posts.isLoading ? (
          <div className="p-8 text-slate-400">Loading posts…</div>
        ) : posts.data?.items.length === 0 ? (
          <div className="p-8 text-slate-400">No posts found.</div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Title</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Slug</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Created</TableHead>
                <TableHead>Updated</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {posts.data?.items.map((post) => (
                <TableRow key={post.id}>
                  <TableCell className="max-w-56 font-medium text-slate-100">
                    {post.title}
                  </TableCell>
                  <TableCell>{post.category.name}</TableCell>
                  <TableCell>
                    <Badge>{post.slug}</Badge>
                  </TableCell>
                  <TableCell>
                    <Badge
                      className={
                        post.status === "draft"
                          ? "text-amber-300"
                          : "text-emerald-300"
                      }
                    >
                      {post.status}
                    </Badge>
                  </TableCell>
                  <TableCell>{date(post.created_at)}</TableCell>
                  <TableCell>{date(post.updated_at)}</TableCell>
                  <TableCell>
                    <div className="flex justify-end gap-2">
                      <Link href={`/modules/naive-rag/posts/${post.id}/edit`}>
                        <Button
                          variant="outline"
                          className="h-8 px-2"
                          aria-label={`Edit ${post.title}`}
                        >
                          <Pencil size={14} />
                        </Button>
                      </Link>
                      <Button
                        variant="outline"
                        className="h-8 px-2 text-rose-300"
                        onClick={() => setPostToDelete(post)}
                        aria-label={`Delete ${post.title}`}
                      >
                        <Trash2 size={14} />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </div>
      <div className="mt-4 flex items-center justify-end gap-3 text-sm text-slate-400">
        <span>
          Page {page} of {totalPages}
        </span>
        <Button
          variant="outline"
          disabled={page <= 1}
          onClick={() => setPage(page - 1)}
        >
          Previous
        </Button>
        <Button
          variant="outline"
          disabled={page >= totalPages}
          onClick={() => setPage(page + 1)}
        >
          Next
        </Button>
      </div>
      <Dialog
        open={Boolean(postToDelete)}
        title="Delete post"
        onClose={() => setPostToDelete(undefined)}
      >
        <p className="text-sm text-slate-300">
          Delete “{postToDelete?.title}”? This cannot be undone.
        </p>
        <div className="mt-6 flex justify-end gap-3">
          <Button variant="outline" onClick={() => setPostToDelete(undefined)}>
            Cancel
          </Button>
          <Button
            className="bg-rose-700 hover:bg-rose-600"
            onClick={remove}
            disabled={mutations.remove.isPending}
          >
            {mutations.remove.isPending ? "Deleting…" : "Delete post"}
          </Button>
        </div>
      </Dialog>
    </div>
  );
}
