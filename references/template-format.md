# Renderer contract · version 1

Requires Python 3.10+ and Pillow. Install the repository's `requirements.txt` in the chosen environment. Everything runs locally. There are no API calls or required accounts.

Run from the repository root (or substitute the installed skill path):

```sh
python3 scripts/make_demo.py --out campaigns/demo
python3 scripts/render_batch.py validate --template campaigns/demo/template.json --csv campaigns/demo/creators.csv
python3 scripts/render_batch.py preview --template campaigns/demo/template.json --csv campaigns/demo/creators.csv --out campaigns/demo/preview-v01
python3 scripts/render_batch.py build --template campaigns/demo/template.json --csv campaigns/demo/creators.csv --out campaigns/demo/exports-v01
```

`validate` writes nothing. `preview` preflights the full list, then selects representative rows; it can include more than three rows when different fields need different stress cases. `build` renders every row. Existing output folders are refused. No automatic posting, uploads, code activation or Git operations occur.

## CSV

```csv
row_id,creator_id,creator_name,code
alex-main,alex,Alex,Alex20
alex-extra,alex,Alex,001EXTRA
robin-main,robin,Robin,ROBIN20
```

Required headers: `row_id`, `creator_id`, `creator_name`, `code`. Add columns for any additional variable. IDs must be lowercase ASCII slugs: letters, digits, hyphens; unique row IDs; creator IDs may repeat. Codes preserve exact characters and must be nonempty, printable ASCII without whitespace. They are never uppercased, numerically parsed or created in a shop. Additional columns are strings too.

Blank/duplicate headers, missing cells, extra cells, duplicate row IDs and unresolved fields stop the run. Leading/trailing spaces are errors, not silently trimmed values. A repeated code is a warning. Do not open and resave the CSV in a tool that converts numeric-looking codes to numbers.

## Template

```json
{
  "version": 1,
  "defaults": {"offer": "Your next adventure starts here"},
  "formats": [{
    "id": "feed",
    "width": 1080,
    "height": 1350,
    "background": "assets/feed-clean.png",
    "fields": [{
      "id": "creator",
      "text": "With {creator_name}",
      "box": [80, 850, 920, 100],
      "font": "assets/brand-font.ttf",
      "font_size": 60,
      "min_font_size": 42,
      "max_lines": 1,
      "color": "#FFFFFF",
      "align": "center",
      "valign": "center",
      "line_spacing": 1.15
    }, {
      "id": "code",
      "text": "{code}",
      "box": [80, 1050, 920, 100],
      "font": "assets/brand-font.ttf",
      "font_size": 72,
      "min_font_size": 36,
      "max_lines": 1,
      "color": "#FFFFFF",
      "align": "center",
      "valign": "center",
      "line_spacing": 1.15
    }]
  }]
}
```

`box` is `[x,y,width,height]` in output pixels. `background` is an orientation-normalised, sRGB PNG/JPEG/WebP with exactly matching dimensions. No implicit resizing, stretching or colour-profile conversion takes place. Maximum canvas: 40 million pixels. Each format must have a different ID. Field IDs must be unique within a format. Field boxes must fit and must not overlap. Use `allow_overlap: true` on a field only when overlap is a deliberate reviewed layout choice.

`font` is a relative TTF/OTF path or `builtin`. Built-in Aileron is only a convenience demonstration font. Supplied fonts are embedded into SVG exports; confirm distribution rights before sharing. SVG editors may ignore embedded fonts. PNGs are the definitive output. No system-font fallback is allowed for missing files.

`font_size` and `min_font_size` are positive integer pixels. Text is fitted downwards to the first size that satisfies the width, height and `max_lines`. Words are not broken; codes should use `max_lines: 1`. Newlines in static text are supported. Whitespace is normalised when wrapping; do not use repeated spaces for alignment. Extra kerning, rich text, vertical/RTL typesetting and emoji fonts are outside v1. Non-Latin scripts and emoji are rejected rather than silently producing unverified output. Latin names with accents are accepted but still need glyph inspection.

Text uses simple `{column_name}` substitutions only, with `{{`/`}}` for literal braces. No expressions, attribute access, conversions or format specifiers. CSV values override `defaults`; an empty supplied required field is an error. Treat copy as plain text, not executable HTML. Colours are `#RRGGBB` or `#RRGGBBAA`.

## Output

```text
exports-v01/
  alex/alex-main-feed.png
  alex/alex-main-feed.svg
  ...
  gallery.html
  contact-sheet-001.jpg
  manifest.json
```

The gallery is offline and uses relative images. Contact sheets are paginated, up to 12 assets per sheet. The manifest contains input hashes, exact row values, resolved field text, chosen font sizes, font hashes and rendered PNG/SVG hashes. It contains personalisation data; keep it private unless intended for sharing. It contains no absolute source paths. Preserve the input master separately; changing a CSV or JSON file does not automatically regenerate old exports.

Errors go to stderr and return nonzero. Preflight errors create no output directory. During rendering the output is staged; a failure removes the staging folder. Batches over 5,000 assets are refused: split large jobs explicitly. A manifest proves what was rendered, not that codes work or that a design is visually approved.
