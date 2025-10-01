# 🛡️ Security Vulnerability Documentation – Project Instructions

## Vulnerability Title
Reflected XSS via Error Parameter in Login Redirect

## CVSSv3 Score & Vector
CVSSv3 Base Score: 6.1  
Vector String: CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N  
Justification: The vulnerability is network-exploitable, requires no privileges, but needs user interaction. A successful attack could leak tokens or perform account takeover if chained with other flaws.

## Executive Summary
An attacker can craft a malicious URL that triggers a reflected Cross-Site Scripting (XSS) attack via the `error` parameter in the login redirect endpoint. This could result in sensitive cookie exfiltration or unauthorized UI manipulation. Since the endpoint is accessible to unauthenticated users, the impact is platform-wide and user-targeted.

## Detailed Technical Analysis
The login redirect endpoint (`/auth/login?error=`) reflects unsanitized user input back into the HTML response. This occurs before any templating or encoding layer is applied, allowing arbitrary JavaScript injection in modern browsers. A typical payload such as `<script>alert(document.cookie)</script>` is executed immediately in the login context, where tokens are often still valid.

Root cause appears to be a lack of input sanitization or output encoding. This pattern suggests the use of a custom-built auth handler without appropriate escaping on the query parameter.

## Impact Assessment (Attacker Mindset)
An attacker could craft a phishing email containing a malicious login URL. When clicked, it executes JavaScript in the login context — potentially stealing cookies, session tokens, or performing UI redressing. In SSO-enabled orgs, this could enable impersonation of legitimate users or harvest auth tokens for secondary attacks.

## Affected Assets
- `src/routes/auth.js:87`
- `https://app.example.com/auth/login?error=<payload>`
- `production`

## Remediation and Mitigation Strategy
### Mitigation Principles
All reflected user input should be HTML-escaped by default. The login handler should reject unknown query parameters or sanitize them before reflection. Additionally, HTTP-only flags on tokens can limit damage.

### Proposed Remediation
```javascript
const escapeHtml = require('escape-html');
const errorMessage = escapeHtml(req.query.error || '');
res.send(`<div>Error: ${errorMessage}</div>`);
```
References
	1.	https://owasp.org/www-community/attacks/xss/
	2.	https://cwe.mitre.org/data/definitions/79.html
	3.	https://portswigger.net/web-security/cross-site-scripting
