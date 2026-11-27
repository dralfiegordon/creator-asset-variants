import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import render_batch as r
from make_demo import make_demo


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.demo=make_demo(self.root/'demo')
        self.template=self.demo/'template.json';self.csv=self.demo/'creators.csv'

    def change_template(self,fn):
        d=json.loads(self.template.read_text());fn(d);self.template.write_text(json.dumps(d))

    def change_rows(self,fn):
        rows=r.read_rows(self.csv);fn(rows)
        with self.csv.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

    def test_batch_mapping_sizes_and_editable_svg(self):
        out=self.root/'exports';r.run('build',self.template,self.csv,out)
        m=json.loads((out/'manifest.json').read_text())
        self.assertEqual(m['asset_count'],10)
        self.assertEqual(len(list(out.rglob('*.png'))),10)
        self.assertEqual(len(list(out.rglob('*.svg'))),10)
        self.assertEqual(len(list((out/'alex').glob('*.png'))),4)
        for a in m['assets']:
            self.assertEqual(next(f['text'] for f in a['fields'] if f['id']=='code'),a['row']['code'])
            self.assertEqual(r.digest((out/a['png']).read_bytes()),a['png_sha256'])
            with Image.open(out/a['png']) as img:self.assertEqual(img.size,(a['width'],a['height']))
            doc=ElementTree.parse(out/a['svg'])
            texts=[el.text for el in doc.findall('.//{http://www.w3.org/2000/svg}text')]
            self.assertIn(a['row']['code'],texts)
        self.assertIn('001EXTRA',(out/'manifest.json').read_text())
        self.assertIn('Jordan20',(out/'manifest.json').read_text())
        self.assertNotIn(str(self.root),(out/'manifest.json').read_text())

    def test_overflow_fails_before_writing(self):
        self.change_rows(lambda rows:rows[0].update(code='W'*300))
        out=self.root/'bad'
        with self.assertRaisesRegex(r.BatchError,'does not fit'):r.run('build',self.template,self.csv,out)
        self.assertFalse(out.exists())

    def test_duplicate_row_fails_and_shared_code_warns(self):
        self.change_rows(lambda rows:rows[1].update(code=rows[0]['code']))
        self.assertTrue(r.run('validate',self.template,self.csv)['warnings'])
        self.change_rows(lambda rows:rows[1].update(row_id=rows[0]['row_id']))
        with self.assertRaisesRegex(r.BatchError,'Duplicate row_id'):r.preflight(self.template,self.csv)

    def test_paths_dimensions_font_and_overlap(self):
        original=self.template.read_text()
        for fn,match in [
            (lambda d:d['formats'][0].update(background='../outside.png'),'escapes'),
            (lambda d:d['formats'][0].update(width=1000),'size mismatch'),
            (lambda d:d['formats'][0]['fields'][0].update(font='missing.ttf'),'Missing asset'),
            (lambda d:d['formats'][0]['fields'][1].update(box=d['formats'][0]['fields'][0]['box']),'Overlapping')]:
            self.template.write_text(original);self.change_template(fn)
            with self.assertRaisesRegex(r.BatchError,match):r.preflight(self.template,self.csv)

    def test_missing_column_expression_and_unsafe_id(self):
        self.change_template(lambda d:d['formats'][0]['fields'][0].update(text='{unknown}'))
        with self.assertRaisesRegex(r.BatchError,'Missing value'):r.preflight(self.template,self.csv)
        with self.assertRaisesRegex(r.BatchError,'simple'):r.resolve_text('{code.__class__}',{'code':'A'})
        with self.assertRaises(r.BatchError):r.slug('../escape')

    def test_html_xml_escaping(self):
        self.change_rows(lambda rows:rows[0].update(creator_name='Avery <script>',code='A&B20'))
        out=self.root/'exports';r.run('build',self.template,self.csv,out)
        self.assertNotIn('<script>',(out/'gallery.html').read_text())
        doc=ElementTree.parse(out/'avery/avery-main-feed.svg')
        self.assertIn('A&B20',[el.text for el in doc.findall('.//{http://www.w3.org/2000/svg}text')])

    def test_preview_covers_fitting_pressure(self):
        plans,_=r.preflight(self.template,self.csv)
        preview=r.selected_preview(plans)
        self.assertTrue(any(p['row']['row_id']=='sam-main' for p in preview))
        self.assertTrue(any(p['row']['row_id'].startswith('alex') for p in preview))
        self.assertEqual({p['format']['id'] for p in preview},{'feed','vertical'})

    def test_render_failure_cleans_staging(self):
        out=self.root/'exports'
        with patch.object(r,'render_asset',side_effect=OSError('disk error')):
            with self.assertRaises(OSError):r.run('build',self.template,self.csv,out)
        self.assertFalse(out.exists());self.assertFalse(list(self.root.glob('.creator-batch-*')))

    def test_existing_output_untouched(self):
        out=self.root/'exports';out.mkdir();(out/'keep.txt').write_text('keep')
        with self.assertRaisesRegex(r.BatchError,'exists'):r.run('build',self.template,self.csv,out)
        self.assertEqual((out/'keep.txt').read_text(),'keep')

    def test_global_copy_change_preserves_codes(self):
        before,_=r.preflight(self.template,self.csv)
        self.change_template(lambda d:d['defaults'].update(offer='A DIFFERENT OFFER'))
        after,_=r.preflight(self.template,self.csv)
        for a,b in zip(before,after):
            old={f['id']:v['text'] for f,v in zip(a['format']['fields'],a['fitted'])}
            new={f['id']:v['text'] for f,v in zip(b['format']['fields'],b['fitted'])}
            self.assertEqual(new['offer'],'A DIFFERENT OFFER');self.assertEqual(old['code'],new['code'])


if __name__=='__main__':unittest.main()
