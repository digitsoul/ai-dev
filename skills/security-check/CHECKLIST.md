# Security Review Checklist

Review **only the changed code** (or the whole repo in `full` mode). For each item, report a finding only when you can point to concrete code; skip items that do not apply.

## 1. Input & Injection
- **Injection**: SQL/NoSQL queries, shell commands, template rendering, LDAP/XPath, or regexes built from untrusted input without parameterization or escaping.
- **XSS**: untrusted data rendered as HTML (`innerHTML`, `dangerouslySetInnerHTML`, `v-html`, unescaped templates) or into URLs/attributes without encoding.
- **Path traversal**: file paths built from user input without normalization and an allow-listed root.
- **Unsafe parsing**: deserializing untrusted data (`pickle`, YAML `load`, Java/PHP object deserialization, `eval`/`Function`), XML with external entities enabled.
- **SSRF**: server-side requests to user-supplied URLs without an allow-list (including redirects and internal IP ranges / cloud metadata endpoints).

## 2. Authentication & Authorization
- Endpoints, actions, or queries missing an authorization check, or checking only on the client.
- Object-level access (IDOR): resources fetched by ID without verifying the caller owns or may access them.
- Session/token handling: tokens in URLs or logs, missing expiry, insecure cookie flags (`HttpOnly`, `Secure`, `SameSite`), predictable reset tokens.
- Missing CSRF protection on state-changing, cookie-authenticated requests.

## 3. Secrets & Sensitive Data
- Hard-coded credentials, API keys, private keys, or tokens (code, config, tests, fixtures, docs).
- Secrets or personal data written to logs, error messages, analytics, or client bundles.
- Secrets shipped in deployable assets (`dist/`, `public/`, mobile bundles) or exposed via public environment variables (e.g., `VITE_*`, `NEXT_PUBLIC_*`).
- Personal data stored or transmitted without need, encryption, or retention limits.

## 4. Cryptography
- Weak or custom algorithms (MD5/SHA-1 for passwords, ECB mode, homemade crypto), hard-coded IVs/salts, `Math.random()` for security tokens.
- Passwords not hashed with a slow KDF (bcrypt, scrypt, Argon2).
- TLS verification disabled (`verify=False`, `rejectUnauthorized: false`).

## 5. Dependencies & Supply Chain
- **Newly added dependencies**: necessary? maintained? typosquat-looking name? pinned in the lockfile?
- Install scripts or `curl | sh` patterns added to build steps.
- Known-vulnerable versions reported by scanners (cross-check scanner output).

## 6. CI/CD & Infrastructure
- GitHub Actions: `pull_request_target` or `workflow_run` workflows that check out and run untrusted PR code; overly broad `permissions:` (prefer read-only defaults); untrusted input interpolated into `run:` (`${{ github.event.* }}`); third-party actions not pinned to a commit SHA.
- Secrets exposed to forks or printed in logs.
- Infrastructure/config: public buckets, open security groups, permissive CORS (`*` with credentials), debug modes enabled in production config.

## 7. Error Handling & Abuse
- Stack traces or internal details returned to users.
- Missing rate limiting or size limits on expensive or public endpoints (login, signup, uploads, search).
- File uploads without type/size validation or stored in executable/public locations.

## Reporting
For each finding: `Severity` (CRITICAL / HIGH / MEDIUM / LOW) · `Confidence` (confirmed / likely / possible) · `Category` (section above) · `Location` (file:line) · one-sentence description · concrete fix.
