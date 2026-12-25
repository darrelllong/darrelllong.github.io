import assert from "node:assert/strict";
import test from "node:test";
import { setPreloaded } from "../src/preloaded.js";
import { getAllPosts, getAllTags, getPreloadedPosts } from "../src/utils/blogLoader.js";

test("a cached homepage picks up new posts and survives a failed refresh", async (t) => {
  const old = { date: "2026-11-30", tags: ["history"] };
  const recent = { date: "2026-12-24", tags: ["algorithms"] };
  setPreloaded({ posts: [old] });
  t.after(() => setPreloaded(null));
  let index = [old];
  const request = t.mock.method(globalThis, "fetch", async () =>
    index ? Response.json(index) : Response.error(),
  );
  assert.deepEqual(getPreloadedPosts(), [old]);
  assert.deepEqual(await getAllPosts(), [old]);
  index = [old, recent];
  assert.deepEqual(await getAllPosts(), [recent, old]);
  assert.deepEqual(request.mock.calls[1].arguments, ["/posts/index.json", { cache: "no-cache" }]);
  index = null;
  const [posts, tags] = await Promise.all([getAllPosts(), getAllTags()]);
  assert.deepEqual(posts, [recent, old]);
  assert.deepEqual(tags, ["algorithms", "history"]);
  assert.equal(request.mock.callCount(), 3);
});
