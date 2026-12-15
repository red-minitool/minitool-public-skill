# Changelog

## minitool-official-publish-bar 0.0.3

- Call `saveImageToPhotosAlbum` directly inside the save button `click` handler so static user-gesture checks (`JS-MEDIA-001`) pass without generic task-dispatch wrappers.

## minitool-cli 0.0.2 / minitool-h5-builder 0.0.2

- Use structured topic keys from the current documentation directory for `docs get`, and re-read the directory on the same site to correct invalid topic IDs on `DOCS_TOPIC_NOT_FOUND`.

## minitool-cli 0.0.2-beta.2

- Document automatic fallback to skills-cn when a public GitHub repository is unreachable and how to select the transport explicitly while keeping the original repository, ref, and skill selection.
- Clarify direct access for private repositories, SSH, and other Git hosts. Authentication errors, missing refs, and local edits retain their existing handling.

## minitool-cli 0.0.1

- Add the CLI foundation skill with skill discovery, scoped installation and updates, source/ref preservation, local-edit protection, and directory-first documentation recall.
- Use the environment supplied by the user or project in command examples; include no private service locations.
- Export the skill into the beta working tree; validation covers format and relative references, not end-to-end platform execution.

## minitool-h5-builder 0.0.1

- Establish the initial distribution baseline with the current H5 workflow, scoped documentation recall, and optional artifact tracing.
- Preserve the existing project entry, build and publishing workflows, business configuration, and validation requirements.

## minitool-official-publish-bar 0.0.1

- Establish the initial distribution baseline with the current component, SDK integration, and client compatibility guidance.
- Include this skill in normal discovery; preserve existing page structure and business behavior.

## minitool-official-publish-bar 0.2.0-beta.2

- Replace the provisional official-listing-ui name with the platform component skill name.
- Include standard components, SVG icons, design tokens and references, runnable examples, and palette verification.
- Map save, selection, and publish actions to the SDK; use file input below client 9.59 and handle unknown versions, cancellation, and failures explicitly.
- Enable normal discovery for this public copy.

## minitool-h5-builder 0.3.0

- Sync the current H5 workflow, platform-document recall, offline ZIP checks, and artifact tracing.
- Keep each skill independently versioned and query platform knowledge through the installed CLI without embedding private addresses.

## official-listing-ui 0.1.0-beta.1

- Add a focused publishing bottom-bar skill for the save, reupload, and post-note actions.
- Separate entry instructions, token inputs, layout guardrails, component references, and verification evidence.
- Distinguish host-provided and H5-rendered bars to avoid duplicate rendering and safe-area clearance.
- Mark exact design tokens, standard icons, and host contracts as pending; do not promote illustrative values or screenshot estimates to official requirements.

## minitool-h5-builder 0.2.4-beta.1

- Prepare the H5 builder 0.2.4 workflow for independent beta distribution.
- Organize skills under `src/<name>/` and declare discovery in `skills.sh.json`.
- Retain offline H5 and ZIP validation guidance; query platform knowledge through CLI commands without embedding service or documentation locations.
- Add project-scoped beta install, check, update, and removal examples.
- Validate every skill in the repository with the pinned Agent Skills reference validator.
