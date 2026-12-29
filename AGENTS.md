# CNC Controller development instructions

- GitHub (johnw-hub/CNC-Controller) is the source of truth. Commit all project source changes, including scripts and tests, with descriptive commits. Preserve a known-working checkpoint.
- For each development change, also provide the user the complete changed files or exact deployment commands needed to use the same committed revision on the Pi. State the commit SHA and what was tested. If awaiting device results, label the commit as unverified on hardware and follow up after testing.
- Read the latest source and project documentation before making changes; do not reconstruct or silently replace working files.
- Keep README and handoff material up to date at meaningful checkpoints. Document environment, dependencies, launch commands, design decisions, outstanding issues and immediate next steps.
- Keep passwords, tokens, private job files, local machine configuration, logs, generated toolpaths and dependency directories out of Git. Do not commit unlicensed third-party source.
- Continue the existing native industrial touchscreen and CNCjs backend workflow. Simulator is development-only. Preserve physical control support and verify machine/work coordinate semantics and state gating before live machine motion.
