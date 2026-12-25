import fm from "front-matter";
import { getPreloaded } from "../preloaded.js";

// The index of posts, and a post, rendered into the page at build time;
// null when the page carries none. Synchronous, for a first render that
// matches the prerendered HTML.
export function getPreloadedPosts() {
  const posts = getPreloaded().posts;
  return posts ? [...posts].sort((a, b) => b.date.localeCompare(a.date)) : null;
}

export function getPreloadedPost(slug) {
  const posts = getPreloadedPosts();
  const body = getPreloaded().postBodies?.[slug];
  if (!posts || body === undefined) return null;
  const meta = posts.find((p) => p.slug === slug);
  return meta ? { ...meta, body } : null;
}

export function tagsOf(posts) {
  const tagSet = new Set();
  for (const post of posts) {
    for (const tag of post.tags || []) {
      tagSet.add(tag);
    }
  }
  return [...tagSet].sort();
}

let postsCache = null;
let postsPromise = null;

async function loadPosts() {
  // Hydrate from the embedded list, then check for posts published since
  // this HTML was cached. Share only requests that are still in flight.
  if (postsPromise) return postsPromise;

  postsPromise = fetchPosts();
  try {
    return await postsPromise;
  } finally {
    postsPromise = null;
  }
}

async function fetchPosts() {
  try {
    // Revalidate the archive after a deployment; a cached index can hide
    // a new post even when its generated page is already available.
    const res = await fetch("/posts/index.json", { cache: "no-cache" });
    if (!res.ok) throw new Error("Unable to load the blog archive.");
    const index = await res.json();
    postsCache = index.sort((a, b) => b.date.localeCompare(a.date));
    return postsCache;
  } catch (error) {
    const fallback = postsCache ?? getPreloadedPosts();
    if (fallback) return fallback;
    throw error;
  }
}

export async function getAllPosts() {
  return loadPosts();
}

export async function getPostBySlug(slug) {
  const posts = await loadPosts();
  const meta = posts.find((p) => p.slug === slug);
  if (!meta) return null;

  const res = await fetch(`/posts/${slug}.md`, { cache: "no-cache" });
  if (!res.ok) return null;

  const raw = await res.text();
  const { body } = fm(raw);

  return { ...meta, body };
}

export async function getAllTags() {
  return tagsOf(await loadPosts());
}

export async function getPostSlugs() {
  const posts = await loadPosts();
  return posts.map((p) => p.slug);
}
