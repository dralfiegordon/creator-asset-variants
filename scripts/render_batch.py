#!/usr/bin/env python3
"""Local template rendering. No network, account access or automatic publishing."""
import argparse
import base64
import csv
import hashlib
import html
import io
import json
import math
import re
import shutil
import string
import sys
import tempfile
import unicodedata
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps, __version__ as pillow_version


class BatchError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise BatchError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def slug(value):
    require(isinstance(value, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', value),
            f'Invalid ID: {value!r}; use lowercase letters, numbers and hyphens.')
    require(value.lower() not in {'con', 'prn', 'aux', 'nul', *(f'com{i}' for i in range(10)),
                                 *(f'lpt{i}' for i in range(10))}, f'Reserved filename: {value}')
    return value


def asset(root, value):
    require(isinstance(value, str) and value, 'Asset path must be a nonempty string.')
    p = Path(value)
    require(not p.is_absolute(), 'Use relative asset paths.')
    resolved = (root / p).resolve()
    require(resolved.is_relative_to(root.resolve()), 'Asset escapes template directory.')
    require(resolved.is_file(), f'Missing asset: {value}')
    return resolved


def integer(n, label, low=1, high=10000):
    require(type(n) is int and low <= n <= high, f'{label} must be an integer from {low} to {high}.')
    return n


def read_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        require(headers and len(headers) == len(set(headers)), 'Missing or duplicate CSV headers.')
        require(all(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', h) for h in headers), 'Invalid CSV header.')
        require({'row_id', 'creator_id', 'creator_name', 'code'} <= set(headers), 'Missing required CSV headers.')
        rows = list(reader)
    require(rows, 'CSV contains no creators.')
    seen = set()
    for i, row in enumerate(rows, 2):
        require(None not in row and all(v is not None for v in row.values()), f'CSV row {i}: wrong cell count.')
        require(all(v == v.strip() for v in row.values()), f'CSV row {i}: leading/trailing whitespace.')
        slug(row['row_id']); slug(row['creator_id'])
        require(row['row_id'] not in seen, f'Duplicate row_id: {row["row_id"]}')
        seen.add(row['row_id'])
        require(row['creator_name'], f'CSV row {i}: empty creator_name.')
        require(re.fullmatch(r'[\x21-\x7e]+', row['code']), f'CSV row {i}: code must be printable ASCII without spaces.')
    return rows


def resolve_text(pattern, values):
    require(isinstance(pattern, str), 'Text must be a string.')
    parts = []
    try:
        parsed = list(string.Formatter().parse(pattern))
    except ValueError as exc:
        raise BatchError(f'Invalid text template: {exc}') from exc
    for literal, key, spec, conversion in parsed:
        parts.append(literal)
        if key is not None:
            require(bool(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key)) and not spec and not conversion,
                    'Only simple {column_name} placeholders are supported.')
            require(key in values and isinstance(values[key], str) and values[key] != '', f'Missing value: {key}')
            parts.append(values[key])
    result = ''.join(parts)
    require(result.strip(), 'Text field resolves to empty text.')
    require(len(result) <= 5000, 'Text field exceeds 5,000 characters.')
    for c in result:
        if c in '\n\t' or ord(c) < 127 and c.isprintable():
            continue
        name = unicodedata.name(c, '')
        require('LATIN' in name or unicodedata.category(c)[0] in {'M','P'} or unicodedata.category(c) == 'Sc' or c in '©®™°',
                f'Unsupported script or symbol {c!r}; v1 supports Latin text, not emoji/RTL.')
    return result


@lru_cache(maxsize=512)
def font_at(font_path, size):
    return ImageFont.load_default(size=size) if font_path == 'builtin' else ImageFont.truetype(font_path, size)


def fit_text(text, field):
    if field['_font'] == 'builtin':
        require(text.isascii(), 'The limited built-in demo font requires ASCII text; supply a font for accents.')
    x, y, w, h = field['box']
    for size in range(field['font_size'], field['min_font_size'] - 1, -1):
        font = font_at(field['_font'], size)
        def width(s):
            b = font.getbbox(s, anchor='ls')
            return b[2] - b[0]
        lines = []
        for paragraph in text.split('\n'):
            words = paragraph.split()
            line = ''
            for word in words:
                candidate = (line + ' ' + word).strip()
                if line and width(candidate) > w:
                    lines.append(line); line = word
                else:
                    line = candidate
            lines.append(line)
        if len(lines) > field['max_lines'] or any(width(line) > w for line in lines):
            continue
        step = math.ceil(size * field['line_spacing'])
        bounds = [font.getbbox(line, anchor='ls') for line in lines]
        top = min(b[1] + i * step for i, b in enumerate(bounds))
        bottom = max(b[3] + i * step for i, b in enumerate(bounds))
        height = bottom - top
        if height > h:
            continue
        v = {'top': 0, 'center': (h-height)/2, 'bottom': h-height}[field['valign']]
        positioned = []
        for i, (line, b) in enumerate(zip(lines, bounds)):
            spare = w-(b[2]-b[0])
            dx = {'left': 0, 'center': spare/2, 'right': spare}[field['align']]
            positioned.append({'text': line, 'x': round(x + dx - b[0], 3),
                               'y': round(y + v - top + i*step, 3)})
        return {'text': text, 'font_size': size, 'lines': positioned}
    raise BatchError(f'Text does not fit field {field["id"]!r} at minimum size: {text!r}')


def load_template(path):
    root = path.parent
    template = json.loads(path.read_text(encoding='utf-8'))
    require(template.get('version') == 1, 'Expected template version 1.')
    defaults = template.get('defaults', {})
    require(isinstance(defaults, dict) and all(isinstance(v, str) for v in defaults.values()), 'Defaults must be strings.')
    formats = template.get('formats')
    require(isinstance(formats, list) and formats, 'At least one format is required.')
    names = set()
    for fmt in formats:
        slug(fmt['id'])
        require(fmt['id'] not in names, 'Duplicate format ID.'); names.add(fmt['id'])
        w = integer(fmt['width'], 'width'); h = integer(fmt['height'], 'height')
        require(w*h <= 40_000_000, 'Canvas exceeds 40 million pixels.')
        bg = asset(root, fmt['background'])
        with Image.open(bg) as image:
            require(image.format in {'PNG', 'JPEG', 'WEBP'}, 'Background must be PNG, JPEG or WebP.')
            require(not getattr(image, 'is_animated', False), 'Animated backgrounds are unsupported.')
            require(image.getexif().get(274, 1) == 1, 'Normalise background orientation before use.')
            require(image.size == (w, h), f'{fmt["id"]}: background size mismatch; prepare a separate layout.')
            require(image.mode in {'RGB', 'RGBA', 'L', 'LA', 'P'}, 'Convert background to sRGB first.')
        fmt['_background'] = str(bg)
        fields = fmt.get('fields')
        require(isinstance(fields, list) and fields, 'Each format needs text fields.')
        field_ids = set()
        for field in fields:
            slug(field['id'])
            require(field['id'] not in field_ids, 'Duplicate field ID.'); field_ids.add(field['id'])
            box = field['box']
            require(isinstance(box, list) and len(box) == 4, 'box needs four integers.')
            x, y, bw, bh = box
            integer(x, 'x', 0); integer(y, 'y', 0); integer(bw, 'box width'); integer(bh, 'box height')
            require(x+bw <= w and y+bh <= h, f'Field {field["id"]} is outside canvas.')
            integer(field['font_size'], 'font_size', 1, 2000)
            integer(field['min_font_size'], 'min_font_size', 1, field['font_size'])
            integer(field.get('max_lines', 1), 'max_lines', 1, 100)
            field.setdefault('max_lines', 1)
            field.setdefault('align', 'left'); field.setdefault('valign', 'top')
            field.setdefault('line_spacing', 1.15)
            require(field['align'] in {'left','center','right'}, 'Invalid align.')
            require(field['valign'] in {'top','center','bottom'}, 'Invalid valign.')
            require(isinstance(field['line_spacing'], (int,float)) and 1 <= field['line_spacing'] <= 3, 'Invalid line_spacing.')
            require(re.fullmatch(r'#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?', field['color']), 'Use a hex colour.')
            fp = field['font']
            field['_font'] = 'builtin' if fp == 'builtin' else str(asset(root, fp))
            font_at(field['_font'], field['font_size'])
        for i, a in enumerate(fields):
            for b in fields[i+1:]:
                ax, ay, aw, ah = a['box']; bx, by, bw, bh = b['box']
                overlap = ax < bx+bw and bx < ax+aw and ay < by+bh and by < ay+ah
                require(not overlap or a.get('allow_overlap') is True or b.get('allow_overlap') is True,
                        f'Overlapping text boxes: {a["id"]}, {b["id"]}.')
    return template


def preflight(template_path, csv_path):
    template = load_template(template_path)
    rows = read_rows(csv_path)
    require(len(rows)*len(template['formats']) <= 5000, 'More than 5,000 assets; split the batch.')
    warnings = []
    codes = {}
    plans = []
    for row in rows:
        if row['code'] in codes:
            warnings.append(f'Shared code {row["code"]!r}: {codes[row["code"]]}, {row["row_id"]}. Confirm intentional.')
        codes[row['code']] = row['row_id']
        values = {**template.get('defaults', {}), **row}
        for fmt in template['formats']:
            fitted = []
            for field in fmt['fields']:
                try:
                    fitted.append(fit_text(resolve_text(field['text'], values), field))
                except BatchError as exc:
                    raise BatchError(f'{row["row_id"]}/{fmt["id"]}: {exc}') from exc
            plans.append({'row': row, 'format': fmt, 'fitted': fitted})
    return plans, warnings


def selected_preview(plans):
    chosen = {plans[0]['row']['row_id']}
    keys = {(p['format']['id'], f['id']) for p in plans for f in p['format']['fields']}
    for fmt_id, field_id in sorted(keys):
        scored = []
        for p in plans:
            if p['format']['id'] != fmt_id:
                continue
            for f, fitted in zip(p['format']['fields'], p['fitted']):
                if f['id'] == field_id:
                    font = font_at(f['_font'], f['font_size'])
                    width = font.getlength(fitted['text'].replace('\n',' '))
                    scored.append(((f['font_size']-fitted['font_size'], width), p['row']['row_id']))
        chosen.add(max(scored)[1])
    return [p for p in plans if p['row']['row_id'] in chosen]


def render_asset(plan, out):
    fmt, row = plan['format'], plan['row']
    target = out/row['creator_id']; target.mkdir(exist_ok=True)
    stem = row['row_id']+'-'+fmt['id']
    with Image.open(fmt['_background']) as original:
        background = original.convert('RGBA')
    image = background.copy()
    buffer = io.BytesIO(); background.save(buffer, format='PNG')
    svg_parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt["width"]}" height="{fmt["height"]}" viewBox="0 0 {fmt["width"]} {fmt["height"]}">',
                 f'<image width="100%" height="100%" href="data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode()}"/>']
    metadata = []
    for i, (field, fitted) in enumerate(zip(fmt['fields'], plan['fitted'])):
        font = font_at(field['_font'], fitted['font_size'])
        font_bytes = font.font_bytes if field['_font'] == 'builtin' else Path(field['_font']).read_bytes()
        family = f'EmbeddedFont{i}'
        mime = 'font/otf' if field['_font'].lower().endswith('.otf') else 'font/ttf'
        svg_parts.append(f'<style>@font-face{{font-family:{family};src:url(data:{mime};base64,{base64.b64encode(font_bytes).decode()})}}</style>')
        layer = Image.new('RGBA', image.size, (0,0,0,0)); draw = ImageDraw.Draw(layer)
        color = ImageColor.getcolor(field['color'], 'RGBA')
        for line in fitted['lines']:
            draw.text((line['x'],line['y']), line['text'], font=font, fill=color, anchor='ls')
            svg_parts.append(f'<text x="{line["x"]}" y="{line["y"]}" font-family="{family}" font-size="{fitted["font_size"]}" fill="{field["color"][:7]}" fill-opacity="{color[3]/255:.5f}">{html.escape(line["text"])}</text>')
        image = Image.alpha_composite(image, layer)
        metadata.append({'id':field['id'], 'text':fitted['text'], 'font_size':fitted['font_size'],
                         'box':field['box'], 'font_sha256':digest(font_bytes)})
    png = target/(stem+'.png'); svg = target/(stem+'.svg')
    image.save(png); svg.write_text('\n'.join(svg_parts)+ '\n</svg>\n', encoding='utf-8')
    with Image.open(png) as check:
        check.load(); require(check.size == (fmt['width'],fmt['height']), 'Export size mismatch.')
    return {'row':row, 'format':fmt['id'], 'width':fmt['width'], 'height':fmt['height'], 'fields':metadata,
            'png':png.relative_to(out).as_posix(), 'svg':svg.relative_to(out).as_posix(),
            'png_sha256':digest(png.read_bytes()), 'svg_sha256':digest(svg.read_bytes()),
            'background_sha256':digest(Path(fmt['_background']).read_bytes())}


def gallery(out, assets):
    sheets = []
    for start in range(0, len(assets), 12):
        subset = assets[start:start+12]
        sheet = Image.new('RGB', (1200, math.ceil(len(subset)/4)*440), '#e9eeed')
        draw = ImageDraw.Draw(sheet)
        for i, item in enumerate(subset):
            x, y = (i%4)*300, (i//4)*440
            with Image.open(out/item['png']) as img:
                thumb = ImageOps.contain(img.convert('RGBA'), (280,365))
                sheet.paste(thumb, (x+(300-thumb.width)//2,y+10+(365-thumb.height)//2), thumb)
            label = item['row']['row_id']+' / '+item['format']
            # Contact-sheet labels are IDs only; full exact values remain in the gallery and manifest.
            for j, chunk in enumerate([label[k:k+34] for k in range(0,len(label),34)][:3]):
                draw.text((x+10,y+385+j*15),chunk,font=ImageFont.load_default(size=12),fill='#102e2b')
        name = f'contact-sheet-{start//12+1:03d}.jpg'; sheet.save(out/name,quality=90); sheets.append(name)
    cards = []
    for a in assets:
        r=a['row']
        cards.append(f'<article><a href="{a["png"]}"><img loading="lazy" src="{a["png"]}" alt="{html.escape(r["creator_name"],quote=True)}"></a><h2>{html.escape(r["creator_name"])}</h2><p>{html.escape(r["code"])}</p><p>{a["format"]} · {a["width"]} × {a["height"]}</p><a href="{a["svg"]}">Editable SVG</a></article>')
    page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Creator asset gallery</title><style>body{font:16px system-ui;background:#eef2f0;color:#14332f;margin:32px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:24px}article{background:white;padding:16px;border-radius:12px;overflow-wrap:anywhere}img{width:100%;height:360px;object-fit:contain}h2{font-size:18px}a{color:#146c61}</style><h1>Creator asset gallery</h1><p>PNG is the definitive render. SVG editing may depend on embedded-font support.</p><main>'+''.join(cards)+'</main></html>'
    (out/'gallery.html').write_text(page,encoding='utf-8')
    return sheets


def run(command, template_path, csv_path, output=None):
    plans, warnings = preflight(template_path, csv_path)
    summary={'mode':command,'rows':len({p['row']['row_id'] for p in plans}), 'assets':len(plans),'warnings':warnings}
    if command == 'validate':
        return summary
    require(output is not None, '--out is required.')
    require(not output.exists(), 'Output already exists; choose a new version directory.')
    if command == 'preview':
        plans=selected_preview(plans)
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.creator-batch-',dir=output.parent))
    try:
        exports=[render_asset(p,stage) for p in plans]
        manifest={'version':1,'mode':command,'renderer':'creator-asset-variants/0.1.0',
                  'pillow_version':pillow_version,'source_rows':summary['rows'],
                  'rendered_rows':len({p['row']['row_id'] for p in plans}), 'asset_count':len(exports),
                  'template_sha256':digest(template_path.read_bytes()), 'csv_sha256':digest(csv_path.read_bytes()),
                  'warnings':warnings,'contact_sheets':gallery(stage,exports),'assets':exports}
        (stage/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        require(not output.exists(), 'Output appeared during render; refusing to replace it.')
        stage.rename(output)
    except BaseException:
        shutil.rmtree(stage,ignore_errors=True)
        raise
    return {**summary,'rendered_assets':len(plans),'rendered_rows':manifest['rendered_rows'],'output':str(output)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['validate','preview','build'])
    parser.add_argument('--template',type=Path,required=True)
    parser.add_argument('--csv',type=Path,required=True)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    try:
        print(json.dumps(run(args.command,args.template,args.csv,args.out),indent=2))
    except (BatchError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
