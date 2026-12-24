# Security checks

Security comes from building it in, not adding it at the end. Use this file twice:
while you design, and again before you call the work done.

Sources:
- [OWASP Top 10:2025](https://owasp.org/Top10/2025/)
- [OWASP ASVS 5.0.0](https://owasp.org/www-project-application-security-verification-standard/) (May 2025)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)

## OWASP Top 10:2025, with what to check

| # | Risk | Check in the code |
|---|---|---|
| A01 | Broken Access Control (it now includes SSRF) | Deny by default. Check permissions on the server for every request, route handler, Server Action and API, and never trust IDs sent by the client. Scope every query to the signed-in user or tenant. For server-side fetches of user-given URLs, allow only listed hosts, and block private and metadata IP addresses. |
| A02 | Security Misconfiguration | Debug off and default accounts gone in production. Least-privilege cloud roles. Security headers set. Storage buckets private. Error pages without stack traces. CORS limited to known origins. |
| A03 | Software Supply Chain Failures | Lockfiles committed, CI installs from them, dependencies audited, Actions pinned to SHAs, signed releases. See `reuse-and-licences.md`. |
| A04 | Cryptographic Failures | TLS everywhere (1.2 or later, 1.3 preferred). Never invent cryptography: use the platform's libraries. Passwords hashed with Argon2id, or scrypt or bcrypt. Secrets and keys in a secret store. Sensitive data encrypted at rest, and not collected at all if you don't need it. |
| A05 | Injection (SQL, NoSQL, OS command, LDAP, template, XSS) | Parameterised queries or an ORM, never string-built SQL. No shell with user input: pass arguments as an array. Output encoding through the framework. HTML sanitised with DOMPurify before rendering. A Content Security Policy. |
| A06 | Insecure Design | Threat-model the main flows: who can do what, what if they lie, what if they repeat it 10,000 times. Rate limits, quotas, and server-side business rules (prices, stock, scores). |
| A07 | Authentication Failures | Use a maintained auth library or service. Offer MFA or passkeys. Rate-limit and lock out login attempts. Session cookies `HttpOnly`, `Secure` and `SameSite=Lax` or `Strict`. Rotate the session on login. Reset tokens are single-use and short-lived. |
| A08 | Software or Data Integrity Failures | Verify signatures on updates and webhooks (HMAC). No unsafe deserialisation (`pickle`, Java serialisation) of untrusted data. CI cannot be changed by forks. |
| A09 | Security Logging and Alerting Failures | Log authentication, permission failures and admin actions, with time, actor and request ID, but never passwords, tokens or full card or health data. Alert on spikes. |
| A10 | Mishandling of Exceptional Conditions (new in 2025) | Fail closed: an error must deny, not allow. Handle timeouts, partial failures and retries. Don't leak internals in errors. Transactions roll back on failure. Test the error paths, not just the happy path. |

## ASVS 5.0 levels: how deep to go

ASVS is a list of security requirements to check an app against. It has three
levels:

| Level | Use it for |
|---|---|
| L1 | Every app. The minimum. |
| L2 | Apps with accounts and personal, financial or health data. Most real apps. |
| L3 | Critical systems: payments at scale, medical devices, high-value targets. |

Read the chapters for your app's features, such as authentication, session
management, access control, validation, file handling, API and web service,
configuration and data protection. Turn each requirement that applies into a
test or a checklist item.

## Mobile apps (OWASP MASVS groups)

| Group | Check |
|---|---|
| STORAGE | Keep secrets out of plain files, logs, backups and screenshots. Use the Keychain (iOS) or Keystore with EncryptedSharedPreferences or DataStore (Android). With Expo, use `expo-secure-store`. |
| CRYPTO | Use platform cryptography only, and never hard-code keys. |
| AUTH | Authorise on the server, not only in the app. Biometrics unlock a server-checked session, never a local flag. |
| NETWORK | HTTPS only: App Transport Security on iOS, cleartext blocked on Android. Consider certificate pinning for high-risk apps. |
| PLATFORM | Validate deep links and intents. Use WebView bridges minimally, and turn off JavaScript in WebViews that don't need it. Ask for the fewest permissions. |
| CODE | Keep dependencies current. Validate all input, including data from your own server. |
| RESILIENCE | For high-risk apps: detect root or jailbreak and tampering, and make reverse engineering harder. |
| PRIVACY | Collect the minimum. Fill in the store privacy labels honestly. Get consent before tracking, and let users delete their data. |

The app binary is public: any key shipped inside it can be extracted.

## Secrets

- **Never in code or git.**
  - Keep secrets in `.env` locally, and list `.env` in `.gitignore`.
  - Commit `.env.example` with names only.
  - In production, use the platform's secret store: Vercel or Netlify env vars,
    GitHub Actions secrets, cloud secret managers, EAS secrets.
- **Front-end code is public.** Variables prefixed `NEXT_PUBLIC_`, `VITE_` or
  `EXPO_PUBLIC_` ship to every user. Only public keys go there, such as a
  publishable key or a Supabase anon key protected by row-level security.
- **A leaked key must be rotated.** Deleting the commit does not help, because
  history and forks keep it.
  - Turn on GitHub push protection.
  - Scan with `gitleaks` or `detect-secrets` in CI.

## Web defaults

- Set these headers:
  - `Content-Security-Policy`: start strict, with `default-src 'self'`, and
    allow only what you need;
  - `Strict-Transport-Security`;
  - `X-Content-Type-Options: nosniff`;
  - `Referrer-Policy: strict-origin-when-cross-origin`;
  - `frame-ancestors` in the CSP, against clickjacking.
- Protect against CSRF: use same-site cookies, plus a CSRF token for
  cookie-authenticated form posts. Frameworks such as Django, Rails, Laravel and
  Next.js Server Actions help, but check what yours covers.
- Handle uploads safely:
  - limit size and type, checking the content and not just the extension;
  - give files random names;
  - store them outside the web root or in object storage;
  - serve them with `Content-Disposition` where suitable.
- Rate-limit by user and IP on login, signup, password reset, search and any
  costly endpoint.

## AI and LLM features

Follow the OWASP Top 10 for LLM Applications. The main risks are:
- prompt injection;
- sensitive information disclosure;
- improper output handling;
- excessive agency;
- system prompt leakage;
- unbounded consumption.

In practice:
- Treat model output as untrusted input: validate and encode it before you
  render or run it.
- Give tools the least privilege. Require a human to confirm destructive
  actions.
- Never put secrets in prompts.
- Cap tokens and requests per user.
- Keep retrieved documents scoped to what the user may already see.
- Load the `claude-api` skill before writing any Claude call.

## Before release

- [ ] Every server entry point checks authentication and authorisation, and a
      test proves that user A cannot read user B's data.
- [ ] Inputs are validated on the server with a schema, and errors fail closed.
- [ ] No secrets in the repository or the client bundle, and the secret scan
      is clean.
- [ ] Dependency audit is clean, or each finding is assessed and recorded.
- [ ] Security headers are set, verified with `curl -I` or a scanner such as
      ZAP baseline.
- [ ] Logs record security events, and no sensitive data.
- [ ] Privacy: data collected is listed, minimised, and deletable.
