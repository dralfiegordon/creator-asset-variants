# Release checks

## Recorded local results for v0.1.0

Checked with Python 3.12 and Pillow 13.0.0:

- All 10 automated tests passed.
- A 100-row fictional creator list produced 200 PNGs and 200 SVGs across two formats, with 17 contact sheets. Every code in the manifest matched its source row, including leading zeros and mixed case.
- The five-row demonstration contact sheet was visually reviewed in both formats.

The GitHub Actions workflow is included but has not been run on GitHub. These checks use original demonstration artwork; real customer-design pilots remain outstanding.

## Automated checks

Run `python -m unittest discover -s tests -v`.

The tests exercise full renders, code preservation (including `001EXTRA` and mixed case), multiple variants for one creator, file hashes and image dimensions, real editable SVG text, overflow before output, duplicate IDs, shared-code warnings, unsafe paths, wrong background sizes, absent fonts, overlapping text boxes, missing fields, escaping, representative preview selection, failed-render cleanup, existing-output protection and global-copy changes that preserve codes.

## Visual review

Inspect the generated example at full resolution and at phone size in both ratios. Check contrast, fit, hierarchy, line breaks, spacing and the longest name/code. The offline gallery and contact sheets are convenient evidence, not proof of platform compliance.

## Real-design pilot before a broader release

1. A layered source with its original font and an approved clean export.
2. A flattened design with empty space for a new code.
3. A flattened design with copy over complex imagery that needs a clean source or repair.
4. A long name/code that cannot fit at the minimum size.
5. A global copy correction applied to a 100-row batch.

The correct outcome for missing editable layers or an impossible layout is a precise limitation or a revised, reviewed master—not a claim that all pixels were recovered as editable artwork.

The original demonstration is a functional renderer test. It does not establish that every arbitrary uploaded design can be converted faithfully, or that every SVG editor will honour embedded fonts. Record live pilot results separately without publishing private inputs.
