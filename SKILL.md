---
name: creator-asset-variants
description: Turn an existing designed image into a reusable template and generate Instagram creator assets with personalised names, offer codes and copy. Use for batches of feed, Story or Reel-cover graphics from a creator list. Does not post to Instagram or create discount codes in a commerce system.
---

# Creator Asset Variants

Take an approved design and a creator list. Prepare the artwork once, keep changing text in editable layers, and produce consistent per-creator assets with a manifest and previews. Preserve the user's design; do not redesign it merely to make automation easier.

## Welcome and first use

For a first-use or getting-started request, read [the welcome flow](references/onboarding.md). Show the short, attributed welcome from Alfie, explain the finished outputs and offer a fictional demo or the user's own design. Then guide the user through the relevant inputs, reusing anything already supplied. The creator's welcome is a quoted note; the assistant must not claim to be Alfie.

Skip onboarding for returning work, complete briefs and explicit requests to get straight to the task. Do not repeat the creator invitation on revisions, require a social connection, or turn the preview into an extra approval gate. This conversation begins when the skill is used, not when its files are installed.

## Understand the supplied design

Inspect the actual image or source file before choosing an approach. Identify fixed artwork, existing text, intended variable fields, source dimensions, font, requested output formats and any elements that must stay unchanged. Distinguish a reference screenshot from the artwork intended for output.

Reuse information already supplied. Ask only for missing facts that materially affect the batch: the actual code mapping, unclear offer terms, a missing brand font, or whether existing baked-in copy must be replaced. Never invent codes or change their case, punctuation or leading zeros. New codes in graphics do not create working discounts.

For format choices, offer 4:5 feed and 9:16 vertical as convenient starting canvases, not universal platform requirements. A vertical still may be a Story graphic or Reel cover; it is not a Reel video. Honour supplied dimensions and placement-specific safe areas. Verify current platform guidance if claiming compliance.

## Make a reusable master

Read [template preparation](references/preparing-the-design.md). Choose the least invasive route:

- **Layered source:** preserve the original file and export clean fixed artwork per format. Retain the editable source.
- **Flattened image with clear space:** preserve it as the background and place new text in that space.
- **Flattened image with text to replace:** obtain a clean export where available. Otherwise reconstruct only the affected simple area or use an available image-editing tool for a local cleanup, following the user's authorisation. Inspect the repair. Never claim that wrapping a bitmap in SVG recovered its original layers.

Create a working folder separate from the skill's installed files. Keep the source, clean backgrounds, fonts and template together. The included renderer uses a JSON template with fixed backgrounds and separate text fields. It exports PNGs and editable SVG wrappers containing the fixed image plus real text. The photograph/background remains raster.

Do not stretch a feed composition to portrait. Compose a separate master for each aspect ratio, preserving image proportions and checking visual balance, subject cropping, logo size and readable text. The renderer deliberately requires background dimensions to match the canvas.

Use the actual supplied font. A built-in font is available for demonstrations; disclose substitutions for real designs. If the design cannot be reconstructed faithfully with available assets, complete the useful preparation and state the exact missing input rather than silently delivering a lookalike.

## Bind the creator data

Read [renderer contract](references/template-format.md) before authoring JSON or running the helper. It specifies the CSV, text fields, placement, typography and commands.

Keep all CSV values as strings. Use stable IDs for rows and creator folders; a creator can have several rows with different codes. Validate all rows before rendering. A duplicate row ID is an error; a shared code is a warning to inspect, not automatic evidence of a mistake.

Each text field has a bounded box, explicit font, line limit and minimum size. Prefer a single line for codes. Fit text within those constraints; never silently truncate, rewrite, replace missing values or shrink below the minimum. Check the longest actual text by rendered width, not character count alone.

## Preview before scaling

Run the preflight on the entire CSV, then create a preview. The helper selects representative rows, including those requiring the greatest fitting pressure in each field. Review every format, the longest name/code, small-phone readability and any repaired areas. Numeric fitting does not establish a good composition or valid glyphs.

Show a concise preview and explain any assumptions. If the user requested approval before batching, wait for it. If the supplied master/layout and mapping are already approved and the user requested the complete batch, continue after your own checks without an unnecessary permission loop. A preview step alone does not mandate another approval.

## Generate, verify and hand over

Render to a new output directory. The script stages output before committing it, refuses to overwrite an existing directory and generates one PNG/SVG pair per selected row per format. It writes a manifest, paginated contact sheets and an offline gallery. Rerun into a new version after changes; use one shared master to propagate global corrections.

Check expected versus actual counts, code-to-creator mapping, fonts, copy, contrast, cropping and all warnings. Inspect representative full-resolution PNGs and the contact sheets. Open SVGs when editing portability matters: editors vary in embedded-font support, so PNGs are the authoritative rendered result. Do not imply that an unverified SVG edit preserved exact typography.

Hand over:

- Per-creator folders with named assets.
- Gallery/contact sheets and manifest with exact values, fitted sizes and hashes.
- The reusable template, clean backgrounds, original CSV and permitted font files in the user's private project.
- A ZIP of the export when useful; keep personal data and private assets out of the public skill repository.

Explain what was prepared, which formats and how many creators/variants were generated, and what remains unverified. Do not upload, distribute to creators, publish on social media or push private inputs to GitHub merely because this skill is used.
