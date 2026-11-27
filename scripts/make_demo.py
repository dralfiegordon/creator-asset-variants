#!/usr/bin/env python3
"""Create original geometric demonstration artwork and synthetic creator data."""
import argparse
import csv
import json
from pathlib import Path
from PIL import Image, ImageDraw


def make_demo(out):
    if out.exists():
        raise ValueError('Demo directory exists; choose a new directory.')
    (out/'assets').mkdir(parents=True)
    formats=[]
    for fmt_id,h in [('feed',1350),('vertical',1920)]:
        img=Image.new('RGB',(1080,h),'#F4F0E7');d=ImageDraw.Draw(img)
        d.rounded_rectangle((48,48,1032,h-48),radius=38,outline='#153832',width=2)
        art_y=465 if fmt_id=='feed' else 640
        d.rounded_rectangle((88,art_y,992,art_y+325),radius=26,fill='#EFA987')
        d.ellipse((610,art_y+35,940,art_y+365),fill='#D86643')
        d.rounded_rectangle((150,art_y+60,640,art_y+235),radius=85,fill='#173F36')
        for x in range(735,920,38):
            d.line((x,art_y+40,x,art_y+280),fill='#F8DDC2',width=3)
        d.ellipse((175,art_y+86,300,art_y+211),fill='#F4F0E7')
        bottom_y=940 if fmt_id=='feed' else 1360
        d.rounded_rectangle((88,bottom_y,992,bottom_y+215),radius=24,fill='#173F36')
        image_name=f'assets/{fmt_id}-clean.png';img.save(out/image_name)
        def f(id,text,box,size,minsize,lines=1,color='#173F36',align='left'):
            return dict(id=id,text=text,box=box,font='builtin',font_size=size,min_font_size=minsize,
                        max_lines=lines,color=color,align=align,valign='center',line_spacing=1.12)
        fields=[f('brand','EXAMPLE / STUDIO',[90,90,900,50],30,30),
                f('headline','GOOD THINGS.\nBETTER TOGETHER.',[88,190,910,235],86,72,2),
                f('creator','Picked for you by {creator_name}',[90,art_y+355,900,100],43,28,1),
                f('offer','{offer}',[120,bottom_y+25,840,48],28,24,color='#F4F0E7',align='center'),
                f('code','{code}',[120,bottom_y+87,840,90],70,32,color='#F4F0E7',align='center'),
                f('footer','FICTIONAL DESIGN / DEMONSTRATION ONLY',[90,h-137,900,36],20,18,align='center')]
        formats.append(dict(id=fmt_id,width=1080,height=h,background=image_name,fields=fields))
    (out/'template.json').write_text(json.dumps(dict(version=1,defaults={'offer':'20% OFF YOUR NEXT ORDER'},formats=formats),indent=2)+'\n')
    with (out/'creators.csv').open('w',newline='',encoding='utf-8') as file:
        writer=csv.writer(file)
        writer.writerow(['row_id','creator_id','creator_name','code'])
        writer.writerows([['avery-main','avery','Avery','AVERY20'],
                          ['jordan-main','jordan','Jordan Lee','Jordan20'],
                          ['alex-main','alex','Alexandra Winters','ALEXANDRA20'],
                          ['alex-extra','alex','Alexandra Winters','001EXTRA'],
                          ['sam-main','sam','Sam','SAM-EXAMPLE-2026']])
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    print(make_demo(p.parse_args().out))
