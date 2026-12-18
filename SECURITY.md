# Security policy

frameworx is code that turns into carbon fibre and printed plastic, so "security" here covers two kinds
of problem: the usual software kind, and the kind where a design flaw could make a 7-inch quad come apart
in the air. Both are welcome, and both get taken seriously.

## Reporting a vulnerability

Please **do not open a public issue** for a security problem. Use GitHub's private vulnerability reporting
instead:

**[Report a vulnerability](https://github.com/w0rxbend/frameworx/security/advisories/new)**
(repository **Security** tab, then **Report a vulnerability**).

The report stays private between you and the maintainer until a fix is out. Helpful things to include:

- what is affected (a workflow, a script under `tools/`, the microsite, a frame's code or exported files);
- how to reproduce it, and what an attacker or an unlucky pilot could do with it;
- the commit, tag or release asset you looked at;
- a suggested fix, if you have one (not required).

There is no email address for this project on purpose: everything goes through GitHub.

## What happens next

This is a one-person open-hardware project, not a company with an on-call rota, so these are good-faith
targets rather than an SLA:

| Step | Target |
|---|---|
| Acknowledge the report | within 7 days |
| First assessment (confirmed, needs more info, or not a vulnerability) | within 14 days |
| Fix or mitigation for a confirmed issue | as fast as the severity deserves; you will be kept in the loop |

Once fixed, the advisory is published with credit to you (unless you prefer to stay anonymous).

## In scope

- **Automation**: GitHub Actions workflows in `.github/`, the scripts in `tools/`, the release packaging
  (`<slug>-exports.zip`, `SHA256SUMS`, build provenance attestations).
- **Microsite**: the Astro site in `site/` as served from `https://w0rxbend.github.io/frameworx/`.
- **Frame code**: the Python packages in `frames/*/src/` and anything they do to your machine while
  checking, testing, exporting or rendering.
- **Structural safety**: a design or export defect that makes a frame *unsafe to fly* (an arm section
  that cannot carry the motor, a clearance check that passes when the parts actually collide, a
  manifest that lies about a thickness). If it is serious, report it privately as above; if it is
  minor, a normal issue is fine.

## Out of scope

- Vulnerabilities in third-party dependencies with no frameworx-specific impact: report them upstream.
  Dependabot keeps the pinned versions moving here.
- Crashes caused by flying a frame outside what it was designed for, by modified files, or by hardware
  that does not match the README.
- Anything about the commercial frame that the Tiger Beetle reconstruction was measured from: frameworx is
  not affiliated with or endorsed by its maker.

## Supported versions

Only the newest release and the `main` branch get fixes. Published release assets are never swapped
out after the fact; a fix ships as a new tag.

## Verifying what you downloaded

Every release lists `SHA256SUMS` and each zip carries a build provenance attestation:

```sh
sha256sum --check --ignore-missing SHA256SUMS
gh attestation verify swift-exports.zip --repo w0rxbend/frameworx
```

And because it has to be said: props off on the bench, LiPos charged in a bag, and fly within your local
rules.
