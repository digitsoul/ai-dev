#!/usr/bin/env node
/**
 * Wrangler-compatible Cloudflare Workers Static Assets helper (zero external deps).
 *
 * Subcommands:
 *   manifest <distDir> [--out <path>]
 *     Computes `{ fileCount, manifest, headersBase64?, redirectsBase64? }` matching
 *     Wrangler's BLAKE3(base64(bytes) + extWithoutDot).slice(0, 32) algorithm and
 *     ignore rules, plus base64-encoded `_headers` / `_redirects` if present.
 *
 *   upload --account <accountId> --dist <distDir> --session <sessionJsonPath>
 *     Uploads only the missing asset buckets returned by `assets-upload-session`
 *     using the short-lived session upload JWT (no Cloudflare API token needed).
 *     Session JSON shape: `{ "jwt": "...", "buckets": [["hash1", ...], ...] }`
 *     (or buckets containing `{ "hash": "..." }` objects).
 *     Outputs JSON `{ "uploadedFiles": N, "completionJwt": "..." }`.
 */

import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { extname, join, posix } from 'node:path';

// ---------------------------------------------------------------------------
// Clean-room standard BLAKE3 (256-bit) implementation
// ---------------------------------------------------------------------------

const IV = new Uint32Array([
  0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
  0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
]);
const MSG_PERM = [2, 6, 3, 10, 7, 0, 4, 13, 1, 11, 12, 5, 9, 14, 15, 8];
const CHUNK_START = 1;
const CHUNK_END = 2;
const PARENT = 4;
const ROOT = 8;

function rotr(x, n) {
  return (x >>> n) | (x << (32 - n));
}

function g(state, a, b, c, d, mx, my) {
  state[a] = (state[a] + state[b] + mx) >>> 0;
  state[d] = rotr(state[d] ^ state[a], 16);
  state[c] = (state[c] + state[d]) >>> 0;
  state[b] = rotr(state[b] ^ state[c], 12);
  state[a] = (state[a] + state[b] + my) >>> 0;
  state[d] = rotr(state[d] ^ state[a], 8);
  state[c] = (state[c] + state[d]) >>> 0;
  state[b] = rotr(state[b] ^ state[c], 7);
}

function round(state, m) {
  g(state, 0, 4, 8, 12, m[0], m[1]);
  g(state, 1, 5, 9, 13, m[2], m[3]);
  g(state, 2, 6, 10, 14, m[4], m[5]);
  g(state, 3, 7, 11, 15, m[6], m[7]);
  g(state, 0, 5, 10, 15, m[8], m[9]);
  g(state, 1, 6, 11, 12, m[10], m[11]);
  g(state, 2, 7, 8, 13, m[12], m[13]);
  g(state, 3, 4, 9, 14, m[14], m[15]);
}

function compress(cv, blockWords, counter, blockLen, flags) {
  const state = new Uint32Array([
    cv[0], cv[1], cv[2], cv[3],
    cv[4], cv[5], cv[6], cv[7],
    IV[0], IV[1], IV[2], IV[3],
    counter >>> 0,
    Math.floor(counter / 0x100000000) >>> 0,
    blockLen >>> 0,
    flags >>> 0,
  ]);
  const m = new Uint32Array(blockWords);
  for (let r = 0; r < 7; r += 1) {
    round(state, m);
    if (r < 6) {
      const next = new Uint32Array(16);
      for (let i = 0; i < 16; i += 1) {
        next[i] = m[MSG_PERM[i]];
      }
      m.set(next);
    }
  }
  for (let i = 0; i < 8; i += 1) {
    state[i] ^= state[i + 8];
    state[i + 8] ^= cv[i];
  }
  return state;
}

function bytesToWords(bytes) {
  const words = new Uint32Array(16);
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  for (let i = 0; i < bytes.byteLength; i += 4) {
    if (i + 4 <= bytes.byteLength) {
      words[i >> 2] = view.getUint32(i, true);
    } else {
      let w = 0;
      for (let j = i; j < bytes.byteLength; j += 1) {
        w |= bytes[j] << (8 * (j - i));
      }
      words[i >> 2] = w >>> 0;
    }
  }
  return words;
}

function chunkOutput(chunkBytes, chunkIdx) {
  const blockCount = Math.max(1, Math.ceil(chunkBytes.length / 64));
  let cv = new Uint32Array(IV);
  for (let blockIdx = 0; blockIdx < blockCount - 1; blockIdx += 1) {
    const bStart = blockIdx * 64;
    const words = bytesToWords(chunkBytes.subarray(bStart, bStart + 64));
    const flags = blockIdx === 0 ? CHUNK_START : 0;
    cv = compress(cv, words, chunkIdx, 64, flags).slice(0, 8);
  }
  const lastStart = (blockCount - 1) * 64;
  const lastBlock = chunkBytes.subarray(lastStart);
  let flags = CHUNK_END;
  if (blockCount === 1) {
    flags |= CHUNK_START;
  }
  return {
    inputCv: cv,
    blockWords: bytesToWords(lastBlock),
    counter: chunkIdx,
    blockLen: lastBlock.length,
    flags,
  };
}

function parentOutput(leftCv, rightCv) {
  const words = new Uint32Array(16);
  words.set(leftCv, 0);
  words.set(rightCv, 8);
  return {
    inputCv: IV,
    blockWords: words,
    counter: 0,
    blockLen: 64,
    flags: PARENT,
  };
}

function outputCv(out) {
  return compress(out.inputCv, out.blockWords, out.counter, out.blockLen, out.flags).slice(0, 8);
}

function cvToHex(cv) {
  let hex = '';
  for (let i = 0; i < 8; i += 1) {
    const w = cv[i];
    for (let b = 0; b < 4; b += 1) {
      hex += ((w >>> (8 * b)) & 0xff).toString(16).padStart(2, '0');
    }
  }
  return hex;
}

function blake3Hex(inputBytes) {
  const chunkCount = Math.max(1, Math.ceil(inputBytes.length / 1024));
  const cvStack = [];
  for (let chunkIdx = 0; chunkIdx < chunkCount; chunkIdx += 1) {
    const start = chunkIdx * 1024;
    const end = Math.min(inputBytes.length, start + 1024);
    const out = chunkOutput(inputBytes.subarray(start, end), chunkIdx);
    if (chunkCount === 1) {
      return cvToHex(
        compress(out.inputCv, out.blockWords, out.counter, out.blockLen, out.flags | ROOT).slice(0, 8),
      );
    }
    let cv = outputCv(out);
    let totalChunks = chunkIdx + 1;
    while ((totalChunks & 1) === 0) {
      const left = cvStack.pop();
      const pOut = parentOutput(left, cv);
      if (chunkIdx === chunkCount - 1 && cvStack.length === 0) {
        return cvToHex(
          compress(pOut.inputCv, pOut.blockWords, pOut.counter, pOut.blockLen, pOut.flags | ROOT).slice(
            0,
            8,
          ),
        );
      }
      cv = outputCv(pOut);
      totalChunks >>>= 1;
    }
    cvStack.push(cv);
  }
  let right = cvStack.pop();
  while (cvStack.length > 1) {
    const left = cvStack.pop();
    right = outputCv(parentOutput(left, right));
  }
  const left = cvStack.pop();
  const rootOut = parentOutput(left, right);
  return cvToHex(
    compress(rootOut.inputCv, rootOut.blockWords, rootOut.counter, rootOut.blockLen, rootOut.flags | ROOT).slice(
      0,
      8,
    ),
  );
}

function selfTestBlake3() {
  const seq1025 = new Uint8Array(1025);
  for (let i = 0; i < seq1025.length; i += 1) {
    seq1025[i] = i % 251;
  }
  const checks = [
    [new Uint8Array(0), 'af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262'],
    [Buffer.from('abc'), '6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85'],
    [seq1025, 'd00278ae47eb27b34faecf67b4fe263f82d5412916c1ffd97c8cb7fb814b8444'],
  ];
  for (const [input, expected] of checks) {
    const actual = blake3Hex(input);
    if (actual !== expected) {
      throw new Error(`BLAKE3 self-test failed: got ${actual}, expected ${expected}`);
    }
  }
}

// ---------------------------------------------------------------------------
// Asset discovery, ignore rules, and MIME lookup
// ---------------------------------------------------------------------------

function compileIgnoreMatcher(distDir) {
  const patterns = ['.assetsignore', '_headers', '_redirects', '**/.DS_Store', '**/Thumbs.db', '**/*.map'];
  try {
    const raw = readFileSync(join(distDir, '.assetsignore'), 'utf8');
    for (const line of raw.split(/\r?\n/)) {
      const trimmed = line.trim();
      if (trimmed && !trimmed.startsWith('#')) {
        patterns.push(trimmed);
      }
    }
  } catch {
    // No .assetsignore present
  }

  const regexes = patterns.map((pat) => {
    const clean = pat.replace(/^\/+/, '');
    const escaped = clean
      .replace(/[.+^${}()|[\]\\]/g, '\\$&')
      .replace(/\*\*\//g, '(?:.+/)?')
      .replace(/\*/g, '[^/]*');
    return new RegExp(`^${escaped}$`);
  });

  return (relPosix) => regexes.some((re) => re.test(relPosix));
}

function collectAssets(distDir) {
  const isIgnored = compileIgnoreMatcher(distDir);
  const results = [];

  function walk(absDir, relDir) {
    for (const entry of readdirSync(absDir, { withFileTypes: true })) {
      if (entry.isSymbolicLink()) {
        continue;
      }
      const relPosix = relDir ? posix.join(relDir, entry.name) : entry.name;
      const absPath = join(absDir, entry.name);
      if (entry.isDirectory()) {
        if (!isIgnored(`${relPosix}/`)) {
          walk(absPath, relPosix);
        }
      } else if (entry.isFile()) {
        if (!isIgnored(relPosix)) {
          results.push({ routePath: `/${relPosix}`, absPath });
        }
      }
    }
  }

  walk(distDir, '');
  results.sort((a, b) => a.routePath.localeCompare(b.routePath));
  return results;
}

function hashAssetFile(absPath) {
  const b64 = readFileSync(absPath).toString('base64');
  const ext = extname(absPath).substring(1);
  return blake3Hex(Buffer.from(b64 + ext, 'utf8')).slice(0, 32);
}

function readOptionalSpecialFileBase64(distDir, filename) {
  const filePath = join(distDir, filename);
  if (!existsSync(filePath) || !statSync(filePath).isFile()) {
    return null;
  }
  return readFileSync(filePath).toString('base64');
}

function buildManifest(distDir) {
  if (!existsSync(distDir) || !statSync(distDir).isDirectory()) {
    throw new Error(
      `Assets directory "${distDir}" does not exist or is not a directory. Build the project first or check wrangler config.`,
    );
  }
  const entries = collectAssets(distDir);
  if (entries.length === 0) {
    throw new Error(
      `Assets directory "${distDir}" contains no deployable files. Build the project first or check .assetsignore.`,
    );
  }
  const manifest = {};
  const hashToPath = new Map();
  for (const { routePath, absPath } of entries) {
    const size = statSync(absPath).size;
    if (size > 26_214_400) {
      throw new Error(`Asset ${routePath} exceeds 25 MiB Cloudflare limit (${size} bytes).`);
    }
    const hash = hashAssetFile(absPath);
    manifest[routePath] = { hash, size };
    hashToPath.set(hash, absPath);
  }
  const headersBase64 = readOptionalSpecialFileBase64(distDir, '_headers');
  const redirectsBase64 = readOptionalSpecialFileBase64(distDir, '_redirects');
  return { fileCount: entries.length, manifest, hashToPath, headersBase64, redirectsBase64 };
}

function contentTypeFor(filePath) {
  const ext = extname(filePath).toLowerCase();
  switch (ext) {
    case '.html':
      return 'text/html; charset=utf-8';
    case '.js':
    case '.mjs':
    case '.cjs':
      return 'application/javascript; charset=utf-8';
    case '.css':
      return 'text/css; charset=utf-8';
    case '.json':
      return 'application/json';
    case '.webmanifest':
      return 'application/manifest+json';
    case '.txt':
      return 'text/plain; charset=utf-8';
    case '.csv':
      return 'text/csv; charset=utf-8';
    case '.xml':
      return 'application/xml';
    case '.svg':
      return 'image/svg+xml';
    case '.png':
      return 'image/png';
    case '.jpg':
    case '.jpeg':
      return 'image/jpeg';
    case '.webp':
      return 'image/webp';
    case '.gif':
      return 'image/gif';
    case '.avif':
      return 'image/avif';
    case '.ico':
      return 'image/x-icon';
    case '.wasm':
      return 'application/wasm';
    case '.woff2':
      return 'font/woff2';
    case '.woff':
      return 'font/woff';
    case '.ttf':
      return 'font/ttf';
    case '.otf':
      return 'font/otf';
    case '.pdf':
      return 'application/pdf';
    case '.mp4':
      return 'video/mp4';
    case '.webm':
      return 'video/webm';
    default:
      return 'application/octet-stream';
  }
}

function decodeJwtPayload(jwt) {
  const parts = jwt.split('.');
  if (parts.length < 2) {
    return {};
  }
  return JSON.parse(Buffer.from(parts[1], 'base64url').toString('utf8'));
}

function parseApiResponse(text, status, label) {
  try {
    return JSON.parse(text);
  } catch {
    throw new Error(`${label} returned non-JSON response (HTTP ${status}): ${text.slice(0, 300)}`);
  }
}

async function fetchWithRetry(url, init, attempts = 4) {
  let lastErr;
  for (let i = 0; i < attempts; i += 1) {
    try {
      const resp = await fetch(url, init);
      const text = await resp.text();
      if (resp.status === 429 || resp.status >= 500) {
        const retryAfter = Number(resp.headers.get('retry-after') ?? '1');
        await new Promise((r) => setTimeout(r, Math.max(1, retryAfter) * 1000 * (i + 1)));
        lastErr = new Error(`HTTP ${resp.status}: ${text}`);
        continue;
      }
      return { resp, text };
    } catch (err) {
      lastErr = err;
      await new Promise((r) => setTimeout(r, 1000 * (i + 1)));
    }
  }
  throw lastErr;
}

async function uploadMissingBuckets({ accountId, distDir, sessionPath }) {
  const session = JSON.parse(readFileSync(sessionPath, 'utf8'));
  const uploadJwt = session.jwt;
  const rawBuckets = session.buckets ?? [];
  if (!uploadJwt) {
    throw new Error('Missing "jwt" in upload session JSON.');
  }
  if (rawBuckets.length === 0) {
    return { uploadedFiles: 0, completionJwt: uploadJwt };
  }

  const { hashToPath } = buildManifest(distDir);
  const jwtClaims = decodeJwtPayload(uploadJwt);
  const singleAssetMode = jwtClaims.wrangler_single_asset_uploads === true;
  const normalizedBuckets = rawBuckets.map((bucket) =>
    bucket.map((entry) => (typeof entry === 'string' ? entry : entry.hash)),
  );

  let completionJwt = '';
  let uploadedFiles = 0;

  if (singleAssetMode) {
    for (const hash of normalizedBuckets.flat()) {
      const absPath = hashToPath.get(hash);
      if (!absPath) {
        throw new Error(`Requested hash ${hash} not found in ${distDir}`);
      }
      const { resp, text } = await fetchWithRetry(
        `https://api.cloudflare.com/client/v4/accounts/${accountId}/workers/assets/upload/${hash}`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${uploadJwt}`,
            'Content-Type': contentTypeFor(absPath),
          },
          body: readFileSync(absPath),
        },
      );
      const json = parseApiResponse(text, resp.status, 'Single asset upload');
      if (!resp.ok || !json.success) {
        throw new Error(`Single asset upload failed (${resp.status}): ${text}`);
      }
      uploadedFiles += 1;
      if (json.result?.jwt) {
        completionJwt = json.result.jwt;
      }
    }
  } else {
    for (const bucket of normalizedBuckets) {
      const form = new FormData();
      for (const hash of bucket) {
        const absPath = hashToPath.get(hash);
        if (!absPath) {
          throw new Error(`Requested hash ${hash} not found in ${distDir}`);
        }
        const b64 = readFileSync(absPath).toString('base64');
        form.append(hash, new File([b64], hash, { type: contentTypeFor(absPath) }), hash);
      }
      const { resp, text } = await fetchWithRetry(
        `https://api.cloudflare.com/client/v4/accounts/${accountId}/workers/assets/upload?base64=true`,
        {
          method: 'POST',
          headers: { Authorization: `Bearer ${uploadJwt}` },
          body: form,
        },
      );
      const json = parseApiResponse(text, resp.status, 'Bulk bucket upload');
      if (!resp.ok || !json.success) {
        throw new Error(`Bulk bucket upload failed (${resp.status}): ${text}`);
      }
      uploadedFiles += bucket.length;
      if (json.result?.jwt) {
        completionJwt = json.result.jwt;
      }
    }
  }

  if (!completionJwt) {
    throw new Error('Asset upload completed without returning a completion JWT.');
  }
  return { uploadedFiles, completionJwt };
}

function parseFlags(args) {
  const flags = {};
  const positional = [];
  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    if (arg.startsWith('--')) {
      const key = arg.slice(2);
      const val = args[i + 1];
      if (!val || val.startsWith('--')) {
        flags[key] = 'true';
      } else {
        flags[key] = val;
        i += 1;
      }
    } else {
      positional.push(arg);
    }
  }
  return { flags, positional };
}

selfTestBlake3();

const [cmd, ...rest] = process.argv.slice(2);
const { flags, positional } = parseFlags(rest);

if (cmd === 'manifest') {
  const distDir = positional[0] ?? 'dist';
  const { fileCount, manifest, headersBase64, redirectsBase64 } = buildManifest(distDir);
  const data = {
    fileCount,
    manifest,
    ...(headersBase64 ? { headersBase64 } : {}),
    ...(redirectsBase64 ? { redirectsBase64 } : {}),
  };
  const payload = JSON.stringify(data);
  if (flags.out) {
    writeFileSync(flags.out, payload, 'utf8');
    console.log(
      JSON.stringify({ fileCount, hasHeaders: Boolean(headersBase64), hasRedirects: Boolean(redirectsBase64), out: flags.out }),
    );
  } else {
    console.log(payload);
  }
} else if (cmd === 'upload') {
  const accountId = flags.account;
  const distDir = flags.dist ?? 'dist';
  const sessionPath = flags.session;
  if (!accountId || !sessionPath) {
    throw new Error('Usage: cf-assets.mjs upload --account <id> --dist <dir> --session <jsonPath>');
  }
  const res = await uploadMissingBuckets({ accountId, distDir, sessionPath });
  console.log(JSON.stringify(res));
} else {
  console.error('Usage: cf-assets.mjs <manifest|upload> ...');
  process.exitCode = 1;
}
