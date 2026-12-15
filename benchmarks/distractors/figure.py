"""Regenerate the editable P3 chart with Python's standard library."""
import csv
from pathlib import Path
import sys
from xml.etree.ElementTree import Element, SubElement, ElementTree

root = Path(__file__).resolve().parent
with (root/'results/summary.csv').open() as f:
    rows = list(csv.DictReader(f))
svg = Element('svg', xmlns='http://www.w3.org/2000/svg',width='980',height='470',
              viewBox='0 0 980 470', style='font-family:Arial,sans-serif')
SubElement(svg,'rect',width='980',height='470',fill='white')
def text(x,y,value,style='font-size:15px',anchor='start',color='#213342'):
    SubElement(svg,'text',x=str(x),y=str(y),style=style,fill=color,
               attrib={'text-anchor':anchor}).text=value
def line(x1,y1,x2,y2,color,width=1):
    SubElement(svg,'line',x1=str(x1),y1=str(y1),x2=str(x2),y2=str(y2),
               stroke=color,attrib={'stroke-width':str(width)})
text(28,35,'Session diversity and complete evidence coverage','font-size:23px;font-weight:bold')
text(28,62,'Difference from plain BM25 in percentage points   ·   Five messages   ·   470 LongMemEval S questions')
colors = {'round_robin':'#aa431f','discount':'#2359a1','guard':'#007761'}
for idx,(method,label) in enumerate(zip(colors,['Hard round-robin','Continuous discount','Guarded fifth message'])):
    x=32+idx*292
    line(x,91,x+28,91,colors[method],3)
    text(x+37,96,label)
for arm,left in [('fixed',65),('refit',551)]:
    text(left+185,135,'Fixed weights' if arm=='fixed' else 'Recomputed weights',
         'font-size:17px;font-weight:bold','middle')
    for tick in range(5,-26,-5):
        y=193-8*tick
        line(left,y,left+371,y,'#84929d' if tick==0 else '#dfe6ed')
        text(left-10,y+5,str(tick),anchor='end')
    for method,color in colors.items():
        data=[r for r in rows if r['arm']==arm and r['method']==method]
        points=[]
        for i,row in enumerate(data):
            x=left+i*53
            y=193-800*float(row['gap'])
            if method=='guard':
                text(x,416,row['dose'],anchor='middle')
            points.append(f'{x},{y:.3f}')
            SubElement(svg,'circle',cx=str(x),cy=str(y),r='4',fill=color)
        SubElement(svg,'polyline',points=' '.join(points),stroke=color,fill='none',
                   attrib={'stroke-width':'2.5'})
text(490,450,'Added sessions without marked evidence   ·   Categorical spacing   ·   All averages 45.9 sessions',
     anchor='middle')
ElementTree(svg).write(sys.argv[1],encoding='utf-8',xml_declaration=True)
