<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SPIKE-GROUNDTRUTH — repository governance and provenance
-->

# Changelog

## [Unreleased]

- Add closed local repository metadata and independently bound acceptance policy.
- Add deterministic infrastructure diagnostics, finite strict JSON input and real CLI tests.
- Configure isolated, hash-locked Python development tooling.
- Record architecture-only scope without declaring stimulus-generation support.
- Host the `groundtruth_stimulus.manifest.v1` wire schema under `schemas/` as its reviewed design, with its identifier and its reference to the EMT manifest in the `urn:gotm:schema:` namespace, with a pinned copy of the EVIDENCE-MANIFEST-TOOLKIT manifest schema it refers to. `tools/manifest_schema.py` validates a stimulus manifest's exact bytes against them offline: strict JSON first (UTF-8, no repeated member, no NaN or Infinity, no lone surrogate, integers within the IEEE 754 safe range, finite numbers, at most 4 MiB and 64 levels), then Draft 2020-12 with both schemas checked against their SHA-256 pins. Every issue is located and worded by the tool, never by the parser or the manifest, and no input makes it raise. As a program it prints one canonical JSON object and exits 0, 1, 2 or 3. The nine shape cases of the design's vector specification are its fixtures, each with its exact expected issues. This is structural validation only; no stimulus is generated.
- Move virtualenv to 21.14.13 in the development lock, which fixes PYSEC-2026-4402 (GHSA-cx6f-vjhg-g3cc, CVE-2026-115586): its bash activation script could copy an unescaped `--prompt` value into PS1. virtualenv is a transitive development tool only. The dependency receipt records the new installation, as the canonical environment will hold it, and the release artifacts; its third-party notices differ from the previous release only in the names of the bundled pip and setuptools wheels, and every pinned digest follows the changed files. No other package moves.
- The validator refuses a boolean byte or depth bound, and its command line reads at most one byte beyond the byte bound, so a larger file or an unending stream is refused without being read whole; a test feeds it through a named pipe that stays open.
- The open Dependabot updates are adopted: the development lock moves coverage to 7.17.3, reuse to 6.3.0, ruff to 0.17.6, types-pyyaml to 6.0.12.20261113 and zizmor to 1.32.0; the workflows pin actions/setup-python at v7.1.0, astral-sh/setup-uv at v10.4.0 and github/codeql-action at v4.39.5. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- Title the archive record "SC NEUROMORPHIC COMPUTING SYSTEMS Spike Ground Truth", so it names the group the repository belongs to; only the title changes.
- The development lock moves filelock from 4.2.4 to 4.3.0, which fixes the 30 security advisories pip-audit reports for 4.2.4 (filelock is a development tool dependency). The dependency receipt records what moved, and every pinned digest follows the changed files.
- The README shows the repository's header image, one badge block (CI, GitHub Sponsors, Buy Me a Coffee, the licence, REUSE, OpenSSF Best Practices), the group map linking `docs/ecosystem.md`, the page the group shares, a Standards section, and the PROTOSCIENCE, ANULUM and Fortis Studio logos at fixed heights; the brand marks are kept in `docs/assets/brand/`. `COMPLIANCE.md` and `PRACTICES.md` state, from measured facts, the standards and practices the repository implements and those planned.
- The brand marks and logos are the shared brand kit's files: their metadata is the house set (title, author, description, copyright, comment) with no tool name, and every repository of every group carries the same bytes. The decoded images are unchanged. The ANULUM logo, the Fortis Studio logo and the ANULUM company logo are owner-supplied marks like the others: `REUSE.toml` places them under `LicenseRef-Owner-Supplied-Emblem` instead of the repository licence, and that licence text names them. Every pinned size and digest follows.
- The source release v0.1.0 is archived on Zenodo. The README shows its DOI (10.5281/zenodo.24993234, all versions), `CITATION.cff` carries the version, the release date and both DOIs, and `COMPLIANCE.md` marks Semantic Versioning as implemented. The documentation policy accepts this one DOI and still refuses every other.
- The open Dependabot updates are adopted: the development lock moves coverage to 7.18.0, cyclonedx-bom to 9.0.2, mkdocs-material to 9.8.2, types-pyyaml to 6.0.12.20261122 and zizmor to 1.33.1; the workflows pin astral-sh/setup-uv at v10.4.2. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The open Dependabot updates are adopted: the development lock moves types-pyyaml to 6.0.12.20261206. The dependency receipt records what moved, and every pinned digest follows the changed files.
- `codemeta.json` describes the repository in the CodeMeta vocabulary: name, version, DOI, licence, author, repository and keywords, read from `CITATION.cff`, `.zenodo.json` and `repository-domain.json`. A test fails when the files disagree, and the repository policy requires the file and its licence sidecar.
- The documentation is published on GitHub Pages. The read-only documentation job uploads the site it built, and a new `pages` job of `ci.yml`, run after the `required` gate and only for a push to `main`, deploys it with the pinned `actions/deploy-pages`; it is the only job that holds `pages: write` and `id-token: write`. The workflow policy admits exactly that job and that upload, and refuses any other permission, environment, condition, dependency, runner, action pin or input; `workflow-provenance.json` records both actions.
