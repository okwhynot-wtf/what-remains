"""Bind already engraved pages, add a contents page, bookmarks and score commentary."""
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,A3
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
import pymupdf as fitz
from score import ROOT,BARS,PARTS,BPM,from_source
from notes import NOTES,TIMES

PDF=ROOT/'pdf'
W,H=A4
L,R=43,W-43
S='Helvetica'
T='Times-Roman'
I='Times-Italic'
B='Helvetica-Bold'
K=range(1,11)
GROUPS={k:from_source(k) for k in K}
data={
'Conductor':('Full score','Transposing score   /   A3'),
'Piano':('Piano','Nine reductions and a solo finale   /   A4'),
'Study':('Study score','The Cantor set in ten pieces   /   A4'),
'Parts':('Instrumental parts','Fifty-eight parts in playing order by instrument   /   A4')}
players=['Flute','Clarinet in B flat','Handpan','Bowed steel','Piano tails','Celesta','Harp','Piano','Violin','Viola','Viola II','Cello','Double bass']
def player(tag):
    n=PARTS[tag][0].replace('♭',' flat')
    return 'Viola' if n=='Viola I' else n
def text(x,y,s,z=11,f=S,right=False,col=.07):
    c.setFillGray(col);c.setFont(f,z)
    left=x-stringWidth(s,f,z) if right else x
    assert left>=0 and left+stringWidth(s,f,z)<=W,(s,left)
    c.drawString(left,H-y,s)
def line(y,x=L,end=R,w=.45,col=.25):
    c.setStrokeGray(col);c.setLineWidth(w);c.line(x,H-y,end,H-y)
def para(x,y,s,w,z=13,lead=17,f=T):
    for row in simpleSplit(s,f,z,w):
        text(x,y,row,z,f);y+=lead
    return y
def meta(a,b):
    text(L,39,'W H A T   R E M A I N S',9)
    text(R,39,b,13,T,True)
    line(50)
    line(798)
    text(L,814,'TEN PIECES AFTER THE CANTOR SET',7.4)
    text(R,814,a,8,S,True)
def front(kind):
    cap,sub=data[kind]
    c.drawImage(str(ROOT/'artwork/cover.png'),15,H-634,W-30,W-30,mask='auto')
    line(666)
    text(L,711,cap,33,T)
    text(L,737,sub,12,I)
    text(R,736,'READING EDITION    /    02',8,B,True)
def contents(kind,marks):
    meta('44:13     /     AUDIO EDITION',data[kind][0])
    text(L,113,'Ten pieces',36,T)
    text(L,145,'The numbers follow the continuous recording. Times include the spaces between pieces.',12,I)
    for x,s in [(L,'NO.'),(98,'START'),(180,'BARS'),(249,'PULSE'),(336,'PARTS'),(478,'PAGE')]:
        text(x,190,s,8,B)
    for k in K:
        y=193+32*k
        line(y-21,w=.35,col=.72)
        text(L,y,f'{k:02}',14,T);text(98,y,TIMES[k],11);text(180,y,str(BARS[k]),11)
        text(249,y,str(BPM[k]),11);text(336,y,str(len(GROUPS[k])),11)
        text(R,y,str(marks[k]),12,B,True)
        links.append((1,fitz.Rect(L,y-20,R,y+9),marks[k]-1))
    line(527)
    text(L,568,'Reading this edition',21,T)
    a='The pulse column gives the initial quarter notes per minute. All ten pieces use a common 3/4 bar here. Internal accents can run across many bars. The recording allows time to gather and disperse within the larger phrases.'
    y=para(L,597,a,R-L,12.5,16.5)
    a={'Piano':'In 01 to 09, sing out the voice that has moved from the ensemble into the hands. Octaves and occasional inner notes may be shared freely. In 06, the right hand collects all 2,187 steps of the central line. The finale is the original solo part.',
       'Conductor':'The clarinet in B flat and double bass sound a major second and an octave below the page respectively. Celesta sounds an octave above. The optional piano tails in 06 indicate reversed swells. Empty staves may disappear between entries.',
       'Study':'A short introduction follows. Each numbered chapter opens with an entry map and rehearsal notes. The ensemble score uses written pitches. Clarinet in B flat sounds a major second lower, bass an octave lower and celesta an octave higher.'}[kind]
    y=para(L,y+9,a,R-L,12.5,16.5)
    y=para(L,y+9,'Dynamics, slurs, tempi and releases are editorial suggestions. The printed folios restart with each piece. Select a row above to turn directly to it.',R-L,12.5,16.5)
    assert y<795
def parts_index(marks):
    meta('58 PARTS     /     10 PIECES','Instrumental parts')
    text(L,113,'Players',36,T)
    text(L,145,'Select a page number to open the part. Each part has its own printed page count.',12,I)
    text(L,187,'INSTRUMENT',8,B)
    for k in K:text(153+39*k,187,f'{k:02}',9,B,True)
    for j,name in enumerate(players):
        y=222+31*j
        line(y-20,w=.35,col=.75)
        text(L,y,name,12,T)
        for k in K:
            x=153+39*k
            page=marks.get((name,k))
            text(x,y,str(page or '-'),10,S,True,.07 if page else .68)
            if page:links.append((1,fitz.Rect(x-28,y-17,x+6,y+6),page-1))
    line(610)
    text(L,651,'Before the first reading',20,T)
    y=para(L,679,'In 04 the main viola plays Viola I. A second player takes the plucked inner line. In 06 the reversed piano swells can be left out. In 02 the handpan and bowed steel have independent parts. Piano here means the ensemble part throughout.',R-L,12.5,16)
    para(L,y+8,'Parts follow one another without blank separator pages. For two-sided printing, print each player’s individual files separately. Check the page turns before rehearsal.',R-L,12.5,16)
def prologue():
    meta('PROLOGUE','Study score')
    text(L,112,'A place for the missing third',31,T)
    para(L,155,'Draw a line. Take out its open middle third. Do the same to both lengths that remain. After three cuts in succession, the original span has room for 27 equal cells. Eight of them still hold a piece of the line.',R-L,14,18)
    c.setFillGray(.08)
    for dep in range(4):
        y=252+dep*33
        for i in range(3**dep):
            if all((i//3**j)%3!=1 for j in range(dep)):
                c.rect(L+i*(R-L)/3**dep,H-y,(R-L)/3**dep,6,stroke=0,fill=1)
    text(L,388,'SURVIVING CELLS, COUNTING FROM ZERO',8.2,B)
    text(R,388,'0    2    6    8    18    20    24    26',12,T,True)
    line(412)
    text(L,459,'Let every cell sound',23,T)
    y=para(L,494,'In 06, give each cell an address in base three. Its digits tell us which third to take at each division. Read 0 as left, 1 as middle and 2 as right. Count the middle turns. Even a place that would have disappeared now has a pitch.',R-L,13,17)
    for i,n in enumerate(['D3','A3','D4','C4','F4','G4','A4','A3']):
        x=L+i*(R-L)/8
        line(573,x,x+52)
        text(x,591,str(i)+'  /',9,B)
        text(x,617,n,18,T)
    y=para(L,661,'Seven digits give 2,187 addresses. Address 0000000 sounds D3. Its neighbour 0000001 sounds A3. The centre, 1111111, returns to A3. Read backwards and left trades places with right. Every middle turn stays put, so the pitches return in the same order.',R-L,13,17)
    para(L,y+12,'A tune can be perfectly symmetrical while the musicians who pass it between them take quite different paths home.',R-L,13,17,I)
def commentary(k):
    cap,p1,p2,p3,times=NOTES[k]
    meta('NOTES     /     %02d'%k,'Study score')
    text(L,111,f'{k:02}',36,T)
    text(111,111,cap,29,T)
    text(L,146,f'{TIMES[k]}     /     {BARS[k]} BARS     /     QUARTER  =  {BPM[k]}',9,B)
    line(168)
    text(L,192,'ATTACKS',8,B)
    text(R,192,'Each mark gives the start of a sound. Time runs from left to right.',11,I,True)
    rows=[]
    for tag,lines in GROUPS[k].items():
        for i,seq in enumerate(lines):
            name=PARTS[tag][0].replace('♭',' flat') if tag!='piano' else ('Piano, upper' if i==0 else 'Piano, lower')
            rows.append((name,seq))
    x0=L+96
    space=min(43,180/len(rows))
    centre=306
    for j,(name,seq) in enumerate(rows):
        y=centre+(j-(len(rows)-1)/2)*space
        text(L,y+3,name,9.5,T)
        line(y,x0,R,.32,.72)
        for h in seq:
            x=x0+(R-x0)*h.t/(108*BARS[k])
            height=3+min(10,h.vel/10)
            c.setStrokeGray(.08);c.setLineWidth(.55)
            c.line(x,H-y-height*.5,x,H-y+height*.5)
    for i in range(4):
        x=x0+i*(R-x0)/3
        text(x,425,str(1+i*BARS[k]//3) if i<3 else 'END',8,S,i==3,.35)
    line(440)
    for i,(s,title) in enumerate(zip((p1,p2,p3),('FORM','PHRASING','IN PRACTICE'))):
        y=477+i*88
        text(L,y,title,8.2,B)
        end=para(x0,y,s,R-x0,12.5,16)
        assert end<y+88,(k,i,end)
    line(737)
    text(L,766,'LISTEN',8,B)
    text(x0,766,times,11,I)
def extras(fn,*args):
    global c
    buf=BytesIO()
    c=canvas.Canvas(buf,pagesize=A4,invariant=1)
    fn(*args);c.showPage();c.save()
    return fitz.open(stream=buf.getvalue(),filetype='pdf')
def add(doc,src,size):
    for j in range(len(src)):
        p=doc.new_page(width=size[0],height=size[1])
        p.show_pdf_page(p.rect,src,j)
    src.close()
def volume(kind):
    global links
    links=[];marks={}
    size=A3 if kind=='Conductor' else A4
    doc=fitz.open()
    outline=[[1,data[kind][0],1],[1,'Players' if kind=='Parts' else 'Contents',2]]
    chapters=[]
    pos=4 if kind=='Study' else 3
    if kind=='Parts':
        assert set(player(tag) for tag in PARTS)==set(players)
        for name in players:
            outline.append([1,name,pos])
            for k in K:
                for tag in GROUPS[k]:
                    if player(tag)!=name:continue
                    marks[name,k]=pos
                    f=PDF/f'parts/{k:02}/{tag}.pdf'
                    chapters.append((k,f))
                    outline.append([2,f'{k:02}    {name}',pos])
                    with fitz.open(f) as src:pos+=len(src)
    else:
        if kind=='Study':outline.append([1,'Prologue',3])
        for k in K:
            marks[k]=pos
            f=PDF/('piano' if kind=='Piano' else 'full')/f'{k:02}.pdf'
            chapters.append((k,f))
            outline.append([1,f'No. {k:02}',pos])
            if kind=='Study':
                pos+=1;outline.append([2,'Music',pos])
            with fitz.open(f) as src:pos+=len(src)
    if kind=='Parts':assert len(marks)==sum(map(len,GROUPS.values()))
    add(doc,extras(front,kind),size)
    add(doc,extras(parts_index,marks) if kind=='Parts' else extras(contents,kind,marks),size)
    if kind=='Study':add(doc,extras(prologue),size)
    for k,f in chapters:
        if kind=='Study':add(doc,extras(commentary,k),size)
        add(doc,fitz.open(f),size)
    assert len(doc)==pos-1
    for src,box,dest in links:
        doc[src].insert_link({'kind':fitz.LINK_GOTO,'from':box*fitz.Matrix(size[0]/W,size[1]/H),'page':dest,'to':fitz.Point(0,0)})
    doc.set_toc(outline)
    doc.set_metadata({'title':'What Remains  /  '+data[kind][0],'subject':'Ten Pieces After the Cantor Set  /  Reading edition 02'})
    dest=PDF/(kind+'.pdf')
    doc.save(dest,garbage=4,deflate=True)
    doc.close()
    with fitz.open(dest) as book:
        assert len(book[1].get_links())==len(marks)
        assert len(book.get_toc())==len(outline)
        print(dest.name,len(book),'pages',len(marks),'links')
if __name__=='__main__':
    for kind in data:volume(kind)
