# Creator Asset Variants

![ Creator Asset Variants — Dr Alfie Gordon](assets/promo/cover.jpg)

**One approved design. Editable text. Personal creator codes. A consistent batch of Instagram assets.**

An agent skill for Codex, with a local renderer. Supply a design and a creator list; the agent prepares reusable masters, previews representative variants and generates your batch. No API key, advertising account or platform upload is required for rendering.


## What it does

- Preserves fixed artwork while separating the text that needs to change.
- Creates independent feed and vertical layouts instead of stretching one design.
- Adds names, codes, offers and other CSV fields at scale.
- Fits text within approved boxes and minimum font sizes; rejects overflow.
- Preserves mixed-case and numeric-looking codes exactly.
- Supports multiple variants per creator.
- Exports PNGs and editable SVGs, grouped by creator, with an offline gallery, contact sheets and a manifest.

A flattened photo is not automatically converted into editable vectors. The agent first prepares a clean background and text placement. The renderer then automates personalisation. SVG exports contain the fixed image plus separate real text; the original image remains raster.

## Use with Codex

Copy this repository folder into a supported skills directory and name the folder `creator-asset-variants`. For a project-local installation, put it at `.agents/skills/creator-asset-variants/`, with `SKILL.md` directly inside that folder. See [official skills documentation](https://developers.openai.com/plugins/build/skills).

For a guided start, say:

> Use $creator-asset-variants and walk me through getting started.

You’ll get a short **“Hey, Alfie here”** welcome from the creator, an explanation of the finished asset pack, and a choice between the fictional demo and your own design. Your assistant then helps you supply the artwork, changing text, creator codes and formats, without repeating information you already provided. See the [onboarding experience](references/onboarding.md).

The welcome appears when you use the skill, not automatically when you install it. You can skip it or continue an existing batch directly.

If you already have your image and CSV, say:

> Use $creator-asset-variants. Keep this design intact, make the creator name and personal code editable, and prepare 4:5 feed and 9:16 vertical versions for the attached list. Show the longest-name and longest-code examples before creating the full batch.

For a previously approved template:

> Use $creator-asset-variants with this approved template and updated CSV. Generate all creator packs in a new version folder and return the gallery, manifest and ZIP.

Provide the font if it must match exactly. The skill uses your brand and copy; it does not contain a company-specific style or claims library. Do not commit your campaign assets or creator data to the public repository.

## Try the included original example

![Original demonstration assets](examples/preview.jpg)

Requires Python 3.10+ with Pillow. In a terminal at the repository root:

```sh
python3 -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\Activate.ps1` in Windows PowerShell, then:

```sh
python -m pip install -r requirements.txt
python scripts/make_demo.py --out campaigns/demo
python scripts/render_batch.py validate --template campaigns/demo/template.json --csv campaigns/demo/creators.csv
python scripts/render_batch.py preview --template campaigns/demo/template.json --csv campaigns/demo/creators.csv --out campaigns/demo/preview-v01
python scripts/render_batch.py build --template campaigns/demo/template.json --csv campaigns/demo/creators.csv --out campaigns/demo/exports-v01
```

Open `gallery.html` in the output folder. The example contains five rows for four fictional creators, including two variants for one creator and the code `001EXTRA`. It produces ten PNGs and ten SVGs across two formats.

The demonstration artwork is generated locally from original geometric shapes. All example names, discounts and codes are fictional. No brand assets are downloaded.

## Your own campaign

Start with the agent workflow in [SKILL.md](SKILL.md). See [design preparation](references/preparing-the-design.md) and the exact [template and CSV contract](references/template-format.md). Keep your master, backgrounds, fonts and CSV together in a private campaign folder. Edit the shared copy once and render a new version to update the whole batch.

The script does not remove baked-in text, recognise fonts or infer layout automatically. Those are preparation decisions performed by the agent with suitable assets and tools. Missing clean artwork or the required font may need your input.

## Limits of v0.1.0

- Static assets only. A vertical image is a Story graphic or Reel cover, not an animated Reel.
- Latin-script typography. Emoji, RTL and non-Latin text are deliberately outside this version.
- A separate, correctly sized clean background is required for each format.
- Built-in demo font is ASCII-only. Use your own licensed TTF/OTF for brand fidelity and accented names.
- PNGs are definitive renders. SVG editors differ in embedded-font support; inspect typography after editing.
- No automatic discount creation, Instagram posting, creator messaging or GitHub publishing.
- Template fitting checks cannot replace visual review or verify that an offer code actually works.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests cover exact mappings, leading zeros, multiple variants, overflow, invalid paths, missing fonts, duplicate rows, escaping, output preservation and failed-render cleanup. See [release checks](TESTING.md) for what still requires a real design pilot.

## Publish your copy on GitHub

Use this folder as the repository contents. Review the package, repository name and MIT licence, then upload or push it to your chosen repository. Do not include the private `campaigns/`, `exports/` or `private/` folders. No remote repository has been created by this package.

## Creator

Created by **Dr Alfie Gordon**. [Connect with me on LinkedIn](https://www.linkedin.com/in/alfiegordon/) if you find the skill useful or want to share what you make. Connecting is optional; there is no sign-up or usage reporting to the creator.

## Licence and dependencies

Original code, instructions and example artwork are provided under [MIT](LICENSE). This does not license user-supplied designs, photographs, fonts, logos or creator data. Pillow is an external dependency; its licence and its bundled font's terms remain separate. See [third-party notes](THIRD_PARTY.md).
