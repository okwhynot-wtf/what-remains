"""Vector engraving from the editable MusicXML via Verovio and headless Chromium."""
from score import ROOT,OUT,E,PARTS,BARS
import sys, re, os, json, html, hashlib
from pathlib import Path
import verovio
from playwright.sync_api import sync_playwright
import pymupdf as fitz
WIDTHS={
    'piano/03.pdf': 2141, 'parts/08/pizz.pdf': 2020,
    'parts/05/pizz.pdf': 1730, 'parts/03/pizz.pdf': 1740,
    "full/01.pdf": 2820,
    "full/03.pdf": 2873,
    "full/07.pdf": 2397,
    "full/08.pdf": 2766,
    "full/09.pdf": 2820,
    "full/10.pdf": 2141,
    "parts/01/cello.pdf": 1897,
    "parts/02/cello.pdf": 1934,
    "parts/02/piano.pdf": 2141,
    "parts/03/cello.pdf": 1897,
    "parts/05/harp.pdf": 1972,
    "parts/06/cello.pdf": 1897,
    "parts/07/cello.pdf": 1972,
    "parts/08/viola.pdf": 1897,
    "parts/09/bass.pdf": 1972,
    "parts/09/celesta.pdf": 2009,
    "parts/09/piano.pdf": 2060,
    "parts/09/viola.pdf": 2009,
    "parts/09/violin.pdf": 1897,
    "parts/10/piano.pdf": 2141,
    "piano/01.pdf": 2141,
    "piano/10.pdf": 2141
}
PDF=ROOT/'pdf'
WORK=ROOT/'.build'
WORK.mkdir(exist_ok=True)
def label(tag,k):
    if tag=='full':return 'Full score' if k!=10 else 'Solo piano'
    if tag=='piano':return 'Piano reduction' if k!=10 else 'Solo piano'
    return PARTS[tag][0]
def render(page,src,dest,kind,k,tag=None,force=False):
    key=tag or kind
    isfull=kind=='full' and k!=10
    solo=not isfull
    piano=key=='piano' or k==10
    width,height=(297,420) if isfull else (210,297)
    scale=(width/210)
    sw=width-26*scale
    sh=height-39*scale
    logical= (3000 if k==6 else 2660 if k not in (4,7) else 2350) if isfull else 2020 if piano else 1860
    # Give the last system company. These widths were proofed against the reading edition.
    logical=WIDTHS.get(dest.relative_to(PDF).as_posix(),logical)
    H=round(logical*sh/sw)
    opts=dict(pageWidth=logical,pageHeight=H,pageMarginTop=24,pageMarginLeft=24,pageMarginRight=24,
              pageMarginBottom=35,scale=40,svgViewBox=True,header='none',footer='none',
              spacingStaff=8 if isfull else 11,spacingBraceGroup=9 if isfull else 11,
              spacingSystem=8 if isfull else (10 if piano else 13),justifyVertically=True,
              justificationMaxVertical=.17,breaks='auto',font='Bravura',minLastJustification=.55)
    data=src.read_bytes()
    digest=hashlib.sha256(data+json.dumps(opts).encode()+Path(__file__).read_bytes()).hexdigest()
    cache=WORK/(dest.relative_to(PDF).as_posix().replace('/','_')+'.json')
    if not force and dest.is_file() and cache.is_file() and json.loads(cache.read_text())['digest']==digest:
        return json.loads(cache.read_text())
    tree=E.fromstring(data)
    if solo:
        for node in tree.findall('.//score-part/part-name')+tree.findall('.//score-part/part-abbreviation'):node.text=''
    tk=verovio.toolkit()
    assert tk.setOptions(opts)
    assert tk.loadData(E.tostring(tree,encoding='unicode'))
    count=tk.getPageCount()
    assert count>0
    mei=E.fromstring(tk.getMEI())
    pitches=len(mei.findall('.//{*}note'))
    assert pitches==len(tree.findall('.//note/pitch')),(src,pitches,len(tree.findall('.//note/pitch')))
    measures=mei.findall('.//{*}measure')
    assert int(measures[-1].get('n'))<=BARS[k]
    chunks=[];counts=[]
    for i in range(count):
        svg=tk.renderToSVG(i+1)
        counts.append(svg.count('class="measure"'))
        assert counts[-1]>0
        chunks.append('<div class="sheet"><div class="music">'+svg+'</div></div>')
    markup='''<!DOCTYPE html><meta charset="utf-8"><style>
    @page {size:%smm %smm;margin:0}body{margin:0;padding:0}
    .sheet {width:%smm;height:%smm;position:relative;break-after:page}
    .sheet:last-child{break-after:auto}
    .music{position:absolute;left:%smm;top:%smm;width:%smm}
    .music>svg{display:block;width:100%%;height:auto}
    </style>'''%(width,height,width-.4,height-.5,13*scale,21*scale,sw)
    page.set_content(markup+''.join(chunks),wait_until='load')
    page.evaluate('document.fonts.ready')
    # Check SVG geometry before pagination, including the first and last staves.
    boxes=page.evaluate("""Array.from(document.querySelectorAll('.sheet'),s=>{
       let base=s.getBoundingClientRect(),r=s.querySelector('svg').getBoundingClientRect();
       let g=Array.from(s.querySelectorAll('.system')).map(x=>x.getBoundingClientRect());
       return [Math.min(...g.map(x=>x.left))-base.left,base.right-Math.max(...g.map(x=>x.right)),
       Math.min(...g.map(x=>x.top))-base.top,base.bottom-Math.max(...g.map(x=>x.bottom)),g.length]
    })""")
    out=page.pdf(print_background=True,prefer_css_page_size=True,display_header_footer=False)
    pdf=fitz.open(stream=out,filetype='pdf')
    assert len(pdf)==count,(src,len(pdf),count)
    for i,p in enumerate(pdf):
        w,h=p.rect.width,p.rect.height
        left,right=w*.068,w*.932
        col=(.13,.13,.12)
        p.draw_line((left,.059*h),(right,.059*h),color=col,width=.52*scale)
        p.draw_line((left,.948*h),(right,.948*h),color=col,width=.35*scale)
        def txt(x,y,s,f,fs,right=False):
            if right:x-=fitz.get_text_length(s,fontname=f,fontsize=fs*scale)
            p.insert_text((x,y),s,fontsize=fs*scale,fontname=f,color=col)
        txt(left,.047*h,'W H A T   R E M A I N S','helv',9)
        txt(right,.047*h,('No. %02d    /    '%k)+(label(key,k) if not tag else PARTS[tag][0]).replace('♭',' flat'),'tiro',13,True)
        txt(left,.967*h,'TEN PIECES AFTER THE CANTOR SET','helv',7.4)
        txt(right,.967*h,f'{i+1}   /   {count}','helv',8,True)
    dest.parent.mkdir(exist_ok=True,parents=True)
    pdf.save(dest,garbage=4,deflate=True)
    pdf.close()
    rec=dict(path=dest.relative_to(PDF).as_posix(),pages=count,bars=counts,boxes=boxes,digest=digest)
    cache.write_text(json.dumps(rec))
    print(rec['path'],count,flush=True)
    return rec
def main():
    all=[]
    with sync_playwright() as pw:
        opts=dict(headless=True,args=['--mute-audio'])
        if os.getenv('SCORE_BROWSER'):opts['channel']=os.getenv('SCORE_BROWSER')
        browser=pw.chromium.launch(**opts)
        page=browser.new_page()
        for k in [10,*range(1,10)]:
            s=f'{k:02}'
            if len(sys.argv)>1 and s not in sys.argv:continue
            for mode in ('full','piano'):
                all.append(render(page,OUT/mode/(s+'.musicxml'),PDF/mode/(s+'.pdf'),mode,k))
            for p in sorted((OUT/'parts'/s).glob('*.musicxml')):
                all.append(render(page,p,PDF/'parts'/s/(p.stem+'.pdf'),'parts',k,p.stem))
        browser.close()
    (WORK/'pages.json').write_text(json.dumps(all,indent=1))
if __name__=='__main__':main()
