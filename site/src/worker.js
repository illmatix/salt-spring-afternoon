// A Salt Spring Afternoon: serves the static site, and the audio from R2 with byte ranges
// (podcast apps and seeking need them).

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

  const headers = new Headers({
    "accept-ranges": "bytes",
    "content-type": "audio/mpeg",
    "cache-control": "public, max-age=31536000, immutable",
    "access-control-allow-origin": "*",
  });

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
