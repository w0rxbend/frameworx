# CI/CD

What runs on every push, pull request, tag and schedule: the guard, the per-frame rebuilds, the microsite deployment, the releases with checksums and provenance, CodeQL and Dependabot. Plus how to run the same gates locally before you push.

```mermaid
flowchart LR
    PR([pull request]) --> G[guard<br/>English, catalog, lint, links]
    PR --> P[plan<br/>which frames changed]
    P --> F[frame jobs<br/>sync, ruff, check, pytest]
    G --> OK{ci-ok}
    F --> OK
    PR --> PB[Pages: build only]
    MAIN([push to main]) --> G
    MAIN --> ALL[every frame]
    MAIN --> PD[Pages: build + deploy]
    TAG([tag vX.Y.Z]) --> RG[guard] --> PK[package zips] --> AT[attest] --> PU[publish release]
```

All workflows live in [`.github/workflows/`](../../.github/workflows). Every one starts with `permissions: {}` and grants each job only what it needs; every third-party action is pinned to a full commit SHA.

## CI (`ci.yml`)

Runs on pushes to `main`, on every pull request, on a weekly schedule (Mondays 04:23 UTC, to catch drift in wheels, runners and toolchains) and by hand (optionally for a named subset of frames).

### `guard`

| Step | Fails on |
|---|---|
| English guard (`tools/guard/check_english.py`) | Cyrillic anywhere: in text, in escaped forms, in file names, inside CAD zips, STL headers, PNG text chunks and GLB metadata; and any retired project name |
| Catalog contract (`tools/catalog/validate.py`) | a `frame.json` that breaks the contract (see [Adding a frame](../hacking/adding-a-frame.md#framejson)) |
| README in step (`tools/readme/gen_table.py --check`) | a root README whose generated numbers band or frame tables no longer match `frame.json` and the files under `frames/` (run `python3 tools/readme/gen_table.py` to refresh them) |
| Tooling self-tests | the guard's, catalog's, matrix's, release, README and CAD audit tools' own unit tests |
| Ruff | lint and format over every frame and the tooling, at a pinned ruff version |
| Shellcheck | any tracked shell script |
| Relative links (lychee, offline) | a broken relative link or `#anchor` in any Markdown file, this documentation included |

### `plan`

`tools/ci/matrix.py` decides which frames to build:

- **Pull requests:** frames whose files changed (Markdown excepted), plus every frame built on a changed frame. A change to `frames/stinger` therefore rebuilds all eight engine designs. A change to the CI itself rebuilds everything.
- **Main, weekly, manual:** all twenty-eight (or the subset asked for).

Shell Line frames are marked heavy, start first, and get a 180 minute timeout instead of 90. Swift, the slowest, needs about 25 minutes for its check and as long again for its tests on a shared four-core machine. The Armor Line runs with the rest: `check` takes 5 to 10 minutes and the tests 13 to 24 on a shared machine, and the hosted runner finished whole Armor jobs in 9 to 16 minutes. So both limits leave ample room.

### `frame (<slug>)`

One job per frame, in parallel, `fail-fast: false`:

1. Sparse checkout of the frame, `frames/stinger`, the code and tests of the ten Armor frames (they compare themselves with each other) and `tools`.
2. System libraries for VTK, gmsh and the virtual display.
3. `uv` with a cache keyed on that frame's `uv.lock`.
4. `uv sync --frozen`.
5. `uv run --frozen ruff check .` with the frame's own rules.
6. `uv run --frozen <cli> check`: every geometry check.
7. `pytest` under `xvfb-run`, with a JUnit report uploaded as an artifact.
8. `tools/ci/suite_count.py`: the number of tests in that report is the `verified.tests` of the frame's `frame.json`. A pull request that changes only a `frame.json` starts no frame job, so a wrong number there shows up in the next run on `main`.

### `ci-ok`

One aggregate check that passes when every job above passed or was skipped because nothing changed. **Branch protection should require `ci-ok`**, not the individual jobs, so a pull request that touches only docs is not blocked waiting for frame jobs that never ran.

## Pages (`pages.yml`)

Builds the Astro microsite in `site/` and deploys it to GitHub Pages at <https://w0rxbend.github.io/frameworx/>.

- Triggers on changes to `site/`, `docs/`, any frame's `README.md`, `frame.json`, `exports/` or `tests/` (the site shows the manifests, file lists and test counts), Swift's `params.py` (the code excerpt on the landing page), and the workflow itself.
- Pull requests get a build with no deploy, so a broken site never reaches `main`.
- Node comes from `site/.nvmrc`; dependencies from `npm ci` against the committed lockfile.
- One deployment at a time, never cancelled half-way.

The site reads this documentation directly: `docs/nav.json` for the sidebar, each page's first `# Title` and first paragraph for the title and description.

## Releases

A release is a tag. Push `vX.Y.Z` (optionally `-prerelease`) on a commit that is already on `main`:

```sh
git tag v0.1.0
git push origin v0.1.0
```

`release.yml` then runs four jobs:

| Job | Does |
|---|---|
| `guard` | the tag is `vMAJOR.MINOR.PATCH[-PRERELEASE]` and its commit is on `main`; English guard; catalog contract |
| `package` | `tools/release/package.sh --all`: one reproducible `<slug>-exports.zip` per frame and a `SHA256SUMS`; release notes from `tools/release/notes.py` |
| `attest` | verifies the checksums, then creates a signed build provenance attestation for every zip (Sigstore, via GitHub's OIDC) |
| `publish` | verifies the checksums again, then creates the GitHub Release (or re-uploads on a re-run), marking `-` tags as pre-releases |

### What a release contains

| Asset | Contents |
|---|---|
| `<slug>-exports.zip`, one per frame | unpacks into `<slug>/`: the frame's `exports/`, `README.md`, `frame.json`, `LICENSE`, `LICENSE-HARDWARE` |
| `SHA256SUMS` | one line per zip |

The notes are the `CHANGELOG.md` section for the version (when there is one), a download table, and GitHub's generated list of changes.

**Stable links** that always point at the newest release:

```
https://github.com/w0rxbend/frameworx/releases/latest/download/<slug>-exports.zip
https://github.com/w0rxbend/frameworx/releases/latest/download/SHA256SUMS
```

### Verifying a download

```sh
sha256sum --check --ignore-missing SHA256SUMS
gh attestation verify swift-exports.zip --repo w0rxbend/frameworx
```

The first proves the file is the one listed; the second proves it was built by this repository's release workflow from the tagged commit.

### Reproducible zips

Entries are sorted, extra attributes dropped, and every timestamp pinned to the commit time (`SOURCE_DATE_EPOCH`). The same commit gives the same bytes and the same `SHA256SUMS`, locally or in CI: `just release-zip <slug>` builds exactly what a release would.

## CodeQL (`codeql.yml`)

Static analysis of the Python (frames and tooling), the site's TypeScript and JavaScript, and the workflows themselves, with the `security-extended` query suite. Runs on pushes and pull requests to `main` and weekly (Wednesdays 05:41 UTC). Findings appear in the repository's Security tab.

## Dependabot (`dependabot.yml`)

One grouped pull request per ecosystem per month, after a 7-day cool-down so brand-new releases have time to be yanked:

| Ecosystem | Where | Prefix |
|---|---|---|
| GitHub Actions | `/` | `ci` |
| npm | `/site`, `/tools/web3d` | `site` |
| uv | every `/frames/*` | `frames` |

Every Dependabot pull request goes through the same CI, so a dependency bump that changes geometry fails a check before it can merge.

Three updates are ignored on purpose. TypeScript majors are skipped because `@astrojs/check` 0.9 only accepts TypeScript 5 or 6, so a major bump cannot install. In the uv lockfiles, `swift` is skipped because in `frames/swift/uv.lock` it is the frame's own project, which happens to share its name with an unrelated PyPI package. And `hatchling` is skipped because it is only the build backend: no `uv.lock` pins it, so there is no locked version for Dependabot to bump.

## Run it locally first

```sh
just ci                 # guard, catalog, tooling tests, lint (and links if lychee is installed)
just ci-matrix          # which frames CI would build for this branch
just frame <slug>       # check, test, export, render one frame
```

> [!TIP]
> The slow part of CI is the Shell Line. If your change touches `frames/swift`, run `just check swift` and `just test swift` in two terminals before you push, and get a coffee.

## Repository hygiene

- [`CODEOWNERS`](../../.github/CODEOWNERS) assigns every file to the maintainer.
- [Issue templates](../../.github/ISSUE_TEMPLATE) for bugs, frame ideas and build reports; blank issues are off.
- A [pull request template](../../.github/PULL_REQUEST_TEMPLATE.md) asks for the checks you ran and the numbers that moved.
- Security problems, including a design flaw that makes a frame unsafe to fly, go through a private advisory: see [`SECURITY.md`](../../SECURITY.md).
