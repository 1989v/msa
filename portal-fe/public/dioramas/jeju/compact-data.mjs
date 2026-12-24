const encoder = new TextEncoder(),
  decoder = new TextDecoder();
const TAG = "$jcp1";
/** JCP1: UTF-8 JSON skeleton followed by interleaved delta/zigzag varints. */
export function packData(value) {
  const bytes = [];
  const write = (n) => {
    while (n >= 128) {
      bytes.push((n % 128) + 128);
      n = Math.floor(n / 128);
    }
    bytes.push(n);
  };
  function walk(v) {
    if (Object.is(v, -0)) return { [TAG]: ["negativeZero"] };
    if (Array.isArray(v)) {
      if (
        v.length >= 4 &&
        v.every(
          (n) =>
            typeof n === "number" &&
            Number.isFinite(n) &&
            !Object.is(n, -0) &&
            Math.abs(n * 10) <= 1073741823 &&
            Math.round(n * 10) / 10 === n,
        )
      ) {
        const previous = [0, 0];
        v.forEach((n, i) => {
          const current = Math.round(n * 10),
            delta = current - previous[i % 2];
          previous[i % 2] = current;
          write(delta < 0 ? -delta * 2 - 1 : delta * 2);
        });
        return { [TAG]: v.length };
      }
      return v.map(walk);
    }
    if (v && typeof v === "object") {
      const entries = Object.entries(v).map(([k, n]) => [k, walk(n)]);
      return Object.hasOwn(v, TAG)
        ? { [TAG]: ["object", entries] }
        : Object.fromEntries(entries);
    }
    return v;
  }
  const json = encoder.encode(JSON.stringify(walk(value))),
    out = new Uint8Array(8 + json.length + bytes.length);
  out.set([74, 67, 80, 49]);
  new DataView(out.buffer).setUint32(4, json.length, true);
  out.set(json, 8);
  out.set(bytes, 8 + json.length);
  return out;
}
export function unpackData(input) {
  const bytes = input instanceof Uint8Array ? input : new Uint8Array(input);
  if (
    bytes.length < 8 ||
    bytes[0] !== 74 ||
    bytes[1] !== 67 ||
    bytes[2] !== 80 ||
    bytes[3] !== 49
  )
    throw Error("Unsupported compact data version");
  const headerLength = new DataView(
      bytes.buffer,
      bytes.byteOffset,
      bytes.byteLength,
    ).getUint32(4, true),
    start = 8 + headerLength;
  if (start > bytes.length) throw Error("Truncated compact header");
  const skeleton = JSON.parse(decoder.decode(bytes.subarray(8, start)));
  let position = start;
  function restore(v) {
    if (Array.isArray(v)) return v.map(restore);
    if (v && typeof v === "object") {
      if (Object.hasOwn(v, TAG)) {
        const marker = v[TAG];
        if (Array.isArray(marker)) {
          const [kind, payload] = marker;
          if (kind === "negativeZero") return -0;
          if (kind === "object")
            return Object.fromEntries(payload.map(([k, n]) => [k, restore(n)]));
          throw Error("Invalid compact marker");
        }
        const count = marker;
        if (
          !Number.isSafeInteger(count) ||
          count < 4 ||
          count > bytes.length - position
        )
          throw Error("Invalid compact reference");
        const previous = [0, 0],
          result = [];
        for (let i = 0; i < count; i++) {
          let n = 0,
            multiplier = 1,
            byte;
          do {
            if (position >= bytes.length || multiplier > 34359738368)
              throw Error("Truncated compact coordinate");
            byte = bytes[position++];
            n += (byte % 128) * multiplier;
            multiplier *= 128;
          } while (byte >= 128);
          const delta = n % 2 ? -(n + 1) / 2 : n / 2;
          previous[i % 2] += delta;
          result.push(previous[i % 2] / 10);
        }
        return result;
      }
      return Object.fromEntries(
        Object.entries(v).map(([k, n]) => [k, restore(n)]),
      );
    }
    return v;
  }
  const value = restore(skeleton);
  if (position !== bytes.length)
    throw Error("Unexpected trailing compact coordinates");
  return value;
}
export async function decodePackedBytes(input) {
  let bytes = input instanceof Uint8Array ? input : new Uint8Array(input);
  if (bytes[0] === 31 && bytes[1] === 139) {
    if (!("DecompressionStream" in globalThis))
      throw Error(
        "This browser requires native gzip decompression for compact map data",
      );
    bytes = new Uint8Array(
      await new Response(
        new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
      ).arrayBuffer(),
    );
  }
  return unpackData(bytes);
}
export async function decodePackedBase64(encoded) {
  return decodePackedBytes(
    Uint8Array.from(atob(encoded), (c) => c.charCodeAt(0)),
  );
}
export async function loadMapData(rawUrl, packedUrl) {
  const response = await fetch(packedUrl || rawUrl);
  if (!response.ok) throw Error(`Map data unavailable: ${response.status}`);
  return packedUrl
    ? decodePackedBytes(await response.arrayBuffer())
    : response.json();
}
