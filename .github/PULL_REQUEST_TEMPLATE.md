## What and why

<!-- One or two sentences: what changes, and why it is worth it. Link the issue if there is one (Fixes #123). -->

## Frames touched

<!-- Slugs, e.g. `swift`, `stinger` (a change to the Stinger engine rebuilds all of its frames in CI). -->

## How it was checked

<!-- Paste the summary lines, not screenshots. Delete what does not apply. -->

- [ ] `just check <slug>`: every geometry check passes
- [ ] `just test <slug>`: the frame's tests pass
- [ ] `just export <slug>` and `just render <slug>` re-run, and the regenerated `exports/` are committed
- [ ] `just guard`: no Cyrillic, no retired names, binaries included
- [ ] `just catalog`: `frame.json` still honours the contract
- [ ] Docs, the frame README or `CHANGELOG.md` updated where the behaviour or a number changed

## Numbers that moved

<!-- Masses, clearances, wheelbase, test counts: before -> after, straight from the checks or the manifest. -->

## Safety

- [ ] This does not weaken a structural check or a clearance without saying so above.

<!-- Thanks for building with frameworx. Code in. Carbon out. -->
