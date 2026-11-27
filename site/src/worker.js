// A Salt Spring Afternoon: serves the static site, and /audio/<key> with byte ranges (podcast apps
// and seeking need them). The audio comes from R2 when a bucket is bound as AUDIO; otherwise it is
// streamed from the project's GitHub release (AUDIO_ORIGIN), so links never change either way.

const AUDIO_KEY = /^[A-Za-z0-9][\w.-]*\.mp3$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname.startsWith("/audio/")) {
      return audio(request, env, decodeURIComponent(url.pathname.slice("/audio/".length)));
    }
    return env.ASSETS.fetch(request);
  },
};

async function audio(request, env, key) {
  if (!AUDIO_KEY.test(key)) return new Response("Not found", { status: 404 });
  if (request.method !== "GET" && request.method !== "HEAD") {
    return new Response("Method not allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
  }
  return env.AUDIO ? fromR2(request, env, key) : fromOrigin(request, env, key);
}

function audioHeaders() {
  return new Headers({
    "accept-ranges": "bytes",
    "content-type": "audio/mpeg",
    "cache-control": "public, max-age=31536000, immutable", // keys carry a content hash
    "access-control-allow-origin": "*",
  });
}

// GitHub answers with a redirect to signed storage that labels everything as a binary download;
// passing the bytes through here keeps the address on this site and the type as audio/mpeg.
async function fromOrigin(request, env, key) {
  const url = `${env.AUDIO_ORIGIN}/${encodeURIComponent(key)}`;
  const get = (method, range) => fetch(url, {
    method,
    headers: { "user-agent": "salt-spring-afternoon (saltspring.chadpayne.ca)", ...(range ? { range } : {}) },
    redirect: "follow",
  });

  // One range "bytes=a-b" or "bytes=a-" passes through. "The last N bytes" (bytes=-N) is not supported
  // by GitHub's storage, so it becomes an explicit range once the size is known. Anything else gets
  // the whole file, which HTTP allows.
  let range = null;
  const asked = /^bytes=(\d*)-(\d*)$/.exec((request.headers.get("range") ?? "").trim());
  if (asked?.[1]) range = asked[0];
  else if (asked?.[2]) {
    const head = await get("HEAD");
    if (head.status === 404) return new Response("Not found", { status: 404 });
    const size = Number(head.headers.get("content-length"));
    const wanted = Math.min(Number(asked[2]), size);
    if (!size || !wanted) return new Response(null, { status: 416, headers: { "content-range": `bytes */${size || 0}` } });
    range = `bytes=${size - wanted}-${size - 1}`;
  }
  const upstream = await get(request.method, range);
  if (upstream.status === 404) return new Response("Not found", { status: 404 });
  if (upstream.status === 416) {
    return new Response(null, { status: 416, headers: { "content-range": upstream.headers.get("content-range") ?? "" } });
  }
  if (upstream.status !== 200 && upstream.status !== 206) {
    return new Response("The audio is unavailable for a moment. Please try again shortly.", { status: 502 });
  }
  const headers = audioHeaders();
  for (const name of ["content-length", "content-range", "etag", "last-modified"]) {
    const value = upstream.headers.get(name);
    if (value) headers.set(name, value);
  }
  return new Response(request.method === "HEAD" ? null : upstream.body, { status: upstream.status, headers });
}

async function fromR2(request, env, key) {
  const headers = audioHeaders();
  if (request.method === "HEAD") {
    const head = await env.AUDIO.head(key);
    if (!head) return new Response(null, { status: 404 });
    headers.set("etag", head.httpEtag);
    headers.set("content-length", String(head.size));
    return new Response(null, { status: 200, headers });
  }

  const hasRange = request.headers.has("range");
  const object = await env.AUDIO.get(key, hasRange ? { range: request.headers } : {});
  if (!object) return new Response("Not found", { status: 404 });
  headers.set("etag", object.httpEtag);

  if (hasRange && object.range) {
    const { offset, length } = resolveRange(object.range, object.size);
    headers.set("content-range", `bytes ${offset}-${offset + length - 1}/${object.size}`);
    headers.set("content-length", String(length));
    return new Response(object.body, { status: 206, headers });
  }
  headers.set("content-length", String(object.size));
  return new Response(object.body, { status: 200, headers });
}

function resolveRange(range, size) {
  if ("suffix" in range) {
    const length = Math.min(range.suffix, size);
    return { offset: size - length, length };
  }
  const offset = range.offset ?? 0;
  const length = range.length ?? size - offset;
  return { offset, length };
}
