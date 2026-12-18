---
name: push-to-cloudflare
description: Deploy static-asset or Worker web projects to Cloudflare Workers using the pre-authenticated cloudflare MCP server (with Wrangler CLI fallback), starting with a preflight check of required files/config and staging a Cloudflare Preview URL for user review and confirmation before publishing to production. Use whenever asked to deploy, preview, publish, or push a project to Cloudflare Workers.
argument-hint: "[project path]"
disable-model-invocation: true
---
# Push to Cloudflare Workers (Preflight → Preview → Confirm → Publish)

Deploy any static-asset or Cloudflare Workers project safely using a two-gate workflow:
1. Verify required files, config, and Cloudflare account readiness first (ask the user to create/fix anything missing).
2. Stage an immutable Cloudflare Worker **Preview Version** (`deploy=false`) and show its live **Preview URL** so the user can double-check it.
3. Promote that exact staged version to production **only after explicit user confirmation**.

## 1. Authentication Rule — Check `cloudflare` MCP First

- In remote/VM environments, `npx wrangler whoami` often reports *"You are not authenticated"* and `CLOUDFLARE_API_TOKEN` is absent from the shell environment. **Do not** assume Cloudflare is unauthenticated or ask the user for an API token before checking `cloudflare` MCP.
- Always call `cloudflare` MCP `whoami` first (in Claude Code its tools appear as `mcp__cloudflare__*`, or under whatever name the server was added with; in Antigravity, as the configured `cloudflare` MCP server). When connected, `cloudflare` MCP `execute` is already authenticated and can:
  1. Discover Cloudflare accounts, `workers.dev` subdomains, and existing Worker settings/bindings.
  2. Create a deduplicated Workers Static Assets upload session (`assets-upload-session`) and obtain a short-lived upload JWT.
  3. Upload a **staged preview version** (`POST /accounts/{accountId}/workers/workers/{workerName}/versions?deploy=false`) and return its live Preview URL (`result.urls`).
  4. Promote the confirmed `version_id` to 100% production traffic (`POST /accounts/{accountId}/workers/scripts/{workerName}/deployments`).
- The upload JWT returned by `assets-upload-session` authenticates `workers/assets/upload` directly from Node using the bundled `scripts/cf-assets.mjs` helper — unchanged files are automatically deduplicated on Cloudflare's edge so only modified assets are uploaded.
- Fall back to Wrangler CLI (`npx wrangler versions upload` → confirm preview → `npx wrangler versions deploy`, or `npx wrangler preview`) if `cloudflare` MCP is unavailable/disconnected, the project requires Wrangler's TypeScript/framework bundler or Durable Object migrations, or the user explicitly requests CLI/CI deployment.

---

## 2. Step 0 — Preflight Check (Required Before Any Upload)

Before uploading or modifying any Cloudflare resource, verify all required files and data are ready. **If any required item is missing or ambiguous, stop and ask the user to create or confirm it before proceeding.**

### Check A: Cloudflare Auth, Account & Subdomain
1. Call `cloudflare` MCP `whoami`.
   - If `cloudflare` MCP is unavailable, check `npx wrangler whoami` and tell the user if authentication is required.
2. Resolve the target account and `workers.dev` subdomain via `cloudflare` MCP `execute`:
   ```js
   async () => {
     const accounts = await cloudflare.request({ method: 'GET', path: '/accounts' });
     const list = (accounts.result ?? []).map((a) => ({ id: a.id, name: a.name }));
     if (list.length !== 1) return { accounts: list, subdomain: null };
     const sub = await cloudflare.request({
       method: 'GET',
       path: `/accounts/${list[0].id}/workers/subdomain`,
     }).catch(() => ({ result: null }));
     return { accounts: list, subdomain: sub.result?.subdomain ?? null };
   }
   ```
   - If `accounts.length === 0`: stop and ask the user to connect a Cloudflare account.
   - If `accounts.length > 1`: stop and ask the user which account to target.
   - If `subdomain` is `null` and no custom domain/route is configured: stop and ask the user to register a `workers.dev` subdomain or provide a custom domain/route.

### Check B: Wrangler Configuration File
1. Look for `wrangler.jsonc`, `wrangler.json`, or `wrangler.toml` in the project root (or a user-specified config path).
2. Validate required fields:
   - `name` — valid lowercase Worker name (`^[a-z0-9_][a-z0-9-_]*$`, ≤ 63 chars).
   - `compatibility_date` — `YYYY-MM-DD`.
   - At least one deployable target:
     - `assets.directory` (e.g., `./dist`, `./build`, `./out`, `./public`) for Workers Static Assets, and/or
     - `main` (Worker script entrypoint) for Workers with server-side code.
   - Optional fields to respect: `assets.html_handling`, `assets.not_found_handling`, `assets.run_worker_first`, `assets.base_path`, `compatibility_flags`, `workers_dev`, `preview_urls`, `routes` / custom domains, and bindings (`vars`, `kv_namespaces`, `d1_databases`, `r2_buckets`, `durable_objects`, etc.).
3. **If the Wrangler config file is missing or lacks required fields**:
   - Stop and list what is missing.
   - Offer to create/update `wrangler.jsonc` with sensible defaults detected from the workspace (project name from `package.json`, detected build output directory, today's `compatibility_date`, and static/SPA routing settings) and wait for the user to create or approve it.

### Check C: Build Output & Assets Readiness
1. Inspect `package.json` (if present) for build/verification scripts and any origin-dependent environment variables (e.g., `SITE_ORIGIN`, `PUBLIC_URL`, `VITE_SITE_URL`).
2. If `assets.directory` is configured:
   - Check whether the directory exists and is non-empty.
   - If missing or empty:
     - If a build script exists, ask the user to confirm running it now (including any required origin env var).
     - If neither a build script nor built assets exist, stop and ask the user to create the files or specify the build command and output directory.
   - Check for optional `_headers`, `_redirects`, and `.assetsignore` inside `assets.directory`.
   - **Secret scan of deployable assets**: everything in `assets.directory` becomes public. Run the secrets check from `/security-check` on it (`gitleaks dir <assetsDir> --redact --no-banner` if installed, else a pattern search for keys/tokens and `.env`/`*.pem` files). Any finding stops the deploy until the user resolves it.
   - Verify no single asset exceeds Cloudflare's `25 MiB` (`26,214,400` bytes) limit (enforced by `cf-assets.mjs manifest`).
3. If `main` is configured:
   - Verify the entrypoint file exists.
   - Note whether it is already a bundled JS ESM module (uploadable directly in `modules`) or requires a build step / Wrangler CLI bundling first.

### Check D: Target Worker Status, Existing Bindings & Preview Capability
1. Inspect the target Worker (and its latest version's bindings, if it exists):
   ```js
   async () => {
     try {
       const worker = await cloudflare.request({
         method: 'GET',
         path: `/accounts/${accountId}/workers/workers/${workerName}`,
       });
       const latest = await cloudflare.request({
         method: 'GET',
         path: `/accounts/${accountId}/workers/workers/${workerName}/versions/latest`,
       }).catch(() => ({ result: null }));
       return {
         exists: true,
         subdomain: worker.result?.subdomain,
         existingBindings: (latest.result?.bindings ?? []).map((b) => ({
           name: b.name,
           type: b.type,
         })),
       };
     } catch {
       return { exists: false, subdomain: null, existingBindings: [] };
     }
   }
   ```
2. **Bindings safety check**: The Workers v2 `POST .../versions` endpoint replaces the version's binding list (it does not have `keep_bindings`).
   - If `existingBindings` is non-empty (e.g., secrets, KV, D1, R2), preserve unchanged bindings in Step 6 via `{ name, type: 'inherit', version_id: 'latest' }` (or delegate to Wrangler CLI if the Wrangler config adds/changes bindings or Durable Objects).
3. **Cloudflare Preview support check**:
   - **Standard Workers & Workers Static Assets**: Version Preview URLs are natively supported (`https://<8-char-version-id>-<workerName>.<subdomain>.workers.dev`) whenever `subdomain.previews_enabled` is `true` and the account has a `workers.dev` subdomain.
   - **Workers with Durable Objects (including Containers/Sandbox) or Workers for Platforms user Workers**: Cloudflare does not generate Version URLs; inform the user and use Cloudflare Workers Previews (`POST /accounts/{accountId}/workers/workers/{workerName}/previews` or `npx wrangler preview`) instead.
4. **Confirm before mutating**:
   - If the Worker does not exist yet, confirm the new Worker name and target URL with the user before creating it.
   - If the Worker exists with `subdomain.previews_enabled === false`, ask the user whether to enable Preview URLs before staging, or skip preview and deploy directly.

---

## 3. Stage a Preview Version (Default — Before Publishing)

Resolve `<SKILL_DIR>` to the directory containing this `SKILL.md`:
- **Claude Code:** `${CLAUDE_SKILL_DIR}` (substituted automatically, for both plugin and standalone installs).
- **Antigravity:** the folder this skill was loaded from—workspace `.agents/skills/push-to-cloudflare`, or global `~/.gemini/config/skills/push-to-cloudflare` (older builds: `~/.gemini/antigravity/skills/push-to-cloudflare`).
- **Other agents:** locate it with `find ~ -path '*/push-to-cloudflare/scripts/cf-assets.mjs' 2>/dev/null | head -1`.

Temp files use `${TMPDIR:-/tmp}`; if your file-reading tool needs a literal path, resolve it once with `echo "${TMPDIR:-/tmp}"`.

### Step 1: Build (If Needed)
Run the project's build/verification command (if not already fresh) targeting the intended production origin so canonical URLs, sitemaps, and manifests match production.

### Step 2: Ensure Worker Exists & Preview URLs Are Enabled
Respect `workers_dev` and `preview_urls` from Wrangler config when set (defaulting both to `true` for a new Worker unless explicitly disabled in config):
- If the Worker does not yet exist (after user confirmation in Preflight):
  ```js
  async () => {
    return cloudflare.request({
      method: 'POST',
      path: `/accounts/${accountId}/workers/workers`,
      body: {
        name: workerName,
        subdomain: {
          enabled: workersDevEnabled, // default true unless workers_dev === false in wrangler config
          previews_enabled: true,
        },
      },
    });
  }
  ```
- If the Worker exists and the user approved enabling Preview URLs:
  ```js
  async () => {
    return cloudflare.request({
      method: 'PATCH',
      path: `/accounts/${accountId}/workers/workers/${workerName}`,
      body: {
        subdomain: { enabled: currentEnabled, previews_enabled: true },
      },
    });
  }
  ```

### Step 3: Compute Wrangler-Compatible BLAKE3 Manifest (Static Assets)
*(Skip Steps 3–5 if the Worker has no `assets.directory`.)*
```bash
node <SKILL_DIR>/scripts/cf-assets.mjs manifest <assetsDir> --out ${TMPDIR:-/tmp}/cf-manifest.json
```
This writes `{ fileCount, manifest, headersBase64?, redirectsBase64? }` to `${TMPDIR:-/tmp}/cf-manifest.json` (and prints `{ fileCount, hasHeaders, hasRedirects, out }`).

### Step 4: Start Deduplicated Upload Session via `cloudflare` MCP `execute`
Read `${TMPDIR:-/tmp}/cf-manifest.json` (keep `headersBase64` / `redirectsBase64` if present) and call `cloudflare` MCP `execute`:
```js
async () => {
  const manifest = /* parsed manifest object from ${TMPDIR:-/tmp}/cf-manifest.json */;
  const res = await cloudflare.request({
    method: 'POST',
    path: `/accounts/${accountId}/workers/scripts/${workerName}/assets-upload-session`,
    body: { manifest },
  });
  return { jwt: res.result.jwt, buckets: res.result.buckets ?? [] };
}
```
- If `buckets.length === 0`, all assets already exist on Cloudflare; `jwt` is already the `completionJwt` — remove `${TMPDIR:-/tmp}/cf-manifest.json` and skip Step 5.
- Otherwise, write `{ "jwt": ..., "buckets": ... }` to `${TMPDIR:-/tmp}/cf-session.json` (never inside the repository).

### Step 5: Upload Missing Asset Buckets Using the Session JWT
```bash
node <SKILL_DIR>/scripts/cf-assets.mjs upload \
  --account <accountId> \
  --dist <assetsDir> \
  --session ${TMPDIR:-/tmp}/cf-session.json
```
- Prints `{ "uploadedFiles": <N>, "completionJwt": "..." }`.
- **Always clean up temporary files immediately** (whether upload succeeded, failed, or was skipped) so upload JWTs are never left on disk:
  ```bash
  rm -f ${TMPDIR:-/tmp}/cf-manifest.json ${TMPDIR:-/tmp}/cf-session.json
  ```

### Step 6: Upload Staged Preview Version (`deploy=false`)
Upload a new Worker Version **without** routing production traffic using the Workers v2 Versions API:
```js
async () => {
  const modules = [];
  // On Workers v2 Versions API, _headers and _redirects MUST be passed as
  // text/plain modules (base64-encoded via cf-assets.mjs manifest), NOT inside assets.config.
  if (headersBase64) {
    modules.push({
      name: '_headers',
      content_type: 'text/plain',
      content_base64: headersBase64,
    });
  }
  if (redirectsBase64) {
    modules.push({
      name: '_redirects',
      content_type: 'text/plain',
      content_base64: redirectsBase64,
    });
  }
  // If the project also has a bundled Worker script, include its module(s) and set main_module.

  const body = {
    compatibility_date: compatibilityDate, // from wrangler config
    ...(compatibilityFlags?.length ? { compatibility_flags: compatibilityFlags } : {}),
    ...(bindings?.length ? { bindings } : {}), // include { name, type: 'inherit', version_id: 'latest' } for existing bindings
    ...(mainModule ? { main_module: mainModule } : {}),
    ...(modules.length ? { modules } : {}),
    ...(completionJwt
      ? {
          assets: {
            jwt: completionJwt,
            config: assetConfig, // html_handling, not_found_handling, run_worker_first, base_path
          },
        }
      : {}),
    annotations: { 'workers/message': previewMessage },
  };

  const res = await cloudflare.request({
    method: 'POST',
    path: `/accounts/${accountId}/workers/workers/${workerName}/versions`,
    query: { deploy: false },
    body,
  });
  return {
    versionId: res.result.id,
    versionNumber: res.result.number,
    previewUrls: res.result.urls ?? [],
  };
}
```
*(For static-assets-only Workers with no `main` script, omit `main_module`. Attaching `completionJwt` to this version persists the assets permanently on Cloudflare, so the 1-hour upload token expiry does not constrain how long the user takes to review the preview.)*

---

## 4. User Review & Explicit Confirmation Gate (REQUIRED)

**STOP before publishing to production.** Present a clear preview summary to the user:
- **Preview URL**: `<previewUrls[0]>` (live on Cloudflare's edge; production traffic is completely untouched)
- **Staged Version**: `<versionId>` (version `#<versionNumber>`)
- **Target Production URL**: `https://<workerName>.<subdomain>.workers.dev` (or configured custom domain)
- **Upload Summary**: total asset count, newly uploaded vs. deduplicated files, `_headers`/`_redirects` status, preserved bindings (if any), and key Wrangler config values
- *(Note: If the build embeds absolute production origin tags such as `<link rel="canonical">` or `sitemap.xml`, those will still reference the production origin on the Preview URL — this is expected so the exact verified artifact can be promoted unchanged.)*

Ask the user to open and double-check the Preview URL and **explicitly confirm** whether to:
1. **Publish to production** (promote `<versionId>` to 100% traffic), or
2. **Hold / make changes first** (leave production untouched; the staged version remains isolated).

*(Only skip this confirmation gate if the user explicitly instructed you upfront to publish directly to production without previewing.)*

---

## 5. Promote Confirmed Version to Production & Verify

Only after explicit user confirmation, promote that exact previewed `versionId` to 100% production traffic with zero re-upload:
```js
async () => {
  const res = await cloudflare.request({
    method: 'POST',
    path: `/accounts/${accountId}/workers/scripts/${workerName}/deployments`,
    body: {
      strategy: 'percentage',
      versions: [{ version_id: versionId, percentage: 100 }],
      annotations: { 'workers/message': deployMessage },
    },
  });
  return { success: res.success, deployment: res.result };
}
```

### Post-Publish Verification
1. Verify no temp files remain: `rm -f ${TMPDIR:-/tmp}/cf-manifest.json ${TMPDIR:-/tmp}/cf-session.json`.
2. If the project defines a deployment verification script (e.g., in `package.json`), run it against the live production URL; otherwise spot-check the live URL (`HTTP 200` and expected headers).
3. When spot-checking updated HTML routes immediately after publish, pass `-H "Cache-Control: no-cache"` (or wait ~15s for edge cache revalidation across PoPs) so `must-revalidate` PoP caches reflect the new ETag.
4. Report the live production URL, deployment ID, and version ID to the user.