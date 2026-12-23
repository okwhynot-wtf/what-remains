"""Written edition of What Remains. One quarter is 36 units, one bar is 108.
The inputs contain sounding pitches. Only the MusicXML layer transposes them.
Run with Python 3.11 or newer. No external packages needed for the XML."""
from pathlib import Path
from collections import defaultdict,Counter
from dataclasses import dataclass
from itertools import groupby
import json, math, re, sys
import xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'source'
OUT=ROOT/'musicxml'
BARS=[0,96,81,81,18,81,243,90,81,143,81]
BPM=[0,84,54,60,108,72,72,66,60,72,82]
KEY=[0,-1,-1,-1,-1,-2,-1,-3,-1,-1,-1]
# Print order. Name, abbreviation, clef, written offset in semitones, MIDI program (1-based).
PARTS={
 'flute':('Flute','Fl.','G',0,74),'clarinet':('Clarinet in B♭','Cl.','G',2,72),
 'pan':('Handpan','Hpn.','G',0,115),'steel':('Bowed steel','St.','G',0,93),
 'tape':('Piano tails','FX','G',0,96),'celesta':('Celesta','Cel.','G',-12,9),
 'harp':('Harp','Hp.','G',0,47),'piano':('Piano','Pno.','G',0,1),
 'violin':('Violin','Vn.','G',0,41),'high':('Violin','Vn.','G',0,46),
 'bow':('Viola I','Va. I','C',0,42),'inner':('Viola II','Va. II','C',0,46),
 'viola':('Viola','Va.','C',0,42),'cello':('Cello','Vc.','F',0,43),
 'low':('Cello','Vc.','F',0,46),'pizz':('Double bass','Db.','F',12,46),
 'bass':('Double bass','Db.','F',12,44)}
# Directions at the beginnings of bars. All markings are editorial.
CUES={
1:{1:'Con grazia',8:'Lift into the turn',17:'Let the bass sing',33:'A little forward',49:'Make space',65:'With more weight',81:'Ease back',95:'Let ring'},
2:{1:'Quietly, with space',10:'Poco animato',28:'Poco a poco cresc.',41:'Sostenuto',55:'A tempo',64:'Con moto',76:'Perdendosi'},
3:{1:'Floating',10:'Answer in pairs',28:'A little closer',46:'Espressivo',55:'Broaden',64:'A tempo',76:'Calando'},
4:{1:' leggiero',7:'Poco animato',13:'Ease back',17:'Let ring'},
5:{1:'Gently moving',19:'Cantabile',37:'Poco a poco cresc.',46:'Allargando',55:'A tempo',73:'Morendo'},
6:{1:'Even, lightly voiced',28:'Poco animato',55:'Pass the line',82:'Sostenuto',109:'Poco rit.',122:'Tenuto',136:'A tempo',163:'With weight',190:'Cantabile',217:'Meno mosso',235:'Calando'},
7:{1:'With a shared pulse',16:'Sostenuto',28:'Poco cresc.',46:'Quietly again',61:'Con moto',76:'Calando',88:'Let ring'},
8:{1:'Freely, in one breath',13:'Yield to the shorter pulse',28:'Animando',40:'Wait',43:'The answer',55:'Poco a poco cresc.',67:'Rallentando',79:'Even again'},
9:{1:'With restraint',19:'Sostenuto',37:'A little forward',61:'Dolce',73:'Unfold',97:'Con moto',109:'Broadly',129:'Piano alone',138:'Rit.'},
10:{1:'Con moto, rubato',10:'Cantabile',19:'Agitato',26:'Rit.',28:'Meno mosso',37:'Poco animato',43:'Rall.',46:'A tempo',55:'Con fuoco',64:'Poco meno',70:'Rit.',73:'Dolce',78:'Morendo'}}
TEMPI={10:{28:60,37:66,46:74,55:88,64:81,73:73,78:48}}
TECH={'pizz':'pizz., cantabile','low':'pizz.','inner':'pizz.','high':'pizz.','bow':'arco, dolce','violin':'flautando','cello':'arco, dolce','viola':'arco','harp':'l.v.','tape':'reversed, ad lib.','steel':'let ring','pan':'soft fingers'}
@dataclass
class Hit:
    t:int
    ns:tuple
    end:int
    vel:int
    accent:bool=False
    grace:tuple=()
def read(k):
    return json.loads((SRC/f'{k:02}.json').read_text(encoding='utf8'))
def pitch(w):
    return 12*(int(w[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[w[0]]+w.count('#')-w.count('b')
def finale():
    bars=[s.split('|') for s in (SRC/'finale.txt').read_text().splitlines() if '|' in s]
    hands=[[],[]]
    assert len(bars)==81
    weights=[65,61,74,55,59,57,79,67,45]
    for b,lines in enumerate(bars):
        for i,line in enumerate(lines):
            cells=line.split()
            assert 108%len(cells)==0
            unit=108//len(cells)
            for j,w in enumerate(cells):
                if w in ('.','-'):continue
                t=b*108+j*unit
                dur=1
                while j+dur<len(cells) and cells[j+dur]=='-':dur+=1
                ns=tuple(pitch(p) for p in w.rstrip('*').split('+'))
                hands[i].append(Hit(t,ns,t+dur*unit,weights[b//9],w.endswith('*')))
    for b,t,n in read(10)['graces']:
        e=next(e for e in hands[0] if e.t>t and e.t//108==b)
        e.grace+= (n,)
    return {'piano':hands}
def grid(k,tag):
    if (k,tag) in ((1,'harp'),(9,'celesta')):return 4
    if k==8 or (k==6 and tag in ('flute','violin','viola','cello')):return 6
    if k==2 or (k==3 and tag not in ('harp','pizz')):return 36
    return 12
def from_source(k):
    if k==10:return finale()
    groups=defaultdict(lambda:defaultdict(list))
    for tag,rows in read(k)['voices'].items():
        step=grid(k,tag)
        for a,n,v,b in rows:
            t=round(a*36/960/step)*step
            tag2=tag
            if tag=='piano' and k not in (6,8) and n<48:tag2='left'
            groups[tag2][t].append((n,v,(b-a)*36/960))
    # Put chord bass notes on the lower staff while keeping the alternating melody together.
    if k in (1,2,3,5,7,9):
        for t,row in list(groups['piano'].items()):
            for a in row[:]:
                if a[0]<57 and (len(row)>1 or t in groups['left'] and a[0]-min(z[0] for z in groups['left'][t])<=12):
                    if len(row)==1 and a[0]>=50:continue
                    groups['left'][t].append(a);row.remove(a)
            if not row:del groups['piano'][t]
    # Give the inner pedal to the left hand when the right answers more than an octave away.
    if k in (1,9):
        rt,lt=groups['piano'],groups['left']
        for bar in range(BARS[k]):
            times=sorted(t for t in rt if t//108==bar)
            if len(times)<3:continue
            notes=[rt[t][0][0] for t in times]
            if max(notes)-min(notes)<=12:continue
            for t,n in zip(times,notes):
                if n<=min(notes)+2 and n<=62 and t not in lt:
                    lt[t]=rt.pop(t)
    parts={}
    for tag,entries in groups.items():
        v=[]
        for t,ch in sorted(entries.items()):
            ns=tuple(sorted(n for n,_,_ in ch))
            assert len(ns)==len(set(ns)),(k,tag,t,ch)
            d=max(x[2] for x in ch)
            vel=max(x[1] for x in ch)
            if k==6 and tag in ('harp','celesta','piano') and d<31:d=12
            if tag in ('violin','cello','viola','bass','flute','bow'):d+=3
            v.append(Hit(t,ns,t+max(1,round(d)),vel,tag=='pizz' and t%108==0 and vel>=66))
        if v:parts[tag]=[v]
    parts['piano'].append(parts.pop('left',[[]])[0]) if 'piano' in parts else None
    return {n:parts[n] for n in PARTS if n in parts}
def written_key(k,b):
    if k==10 and (28<=b<46 or b>=64):return 2
    return KEY[k]
def spell(n,fifths):
    sharp=fifths>0
    name=('C C# D D# E F F# G G# A A# B' if sharp else 'C C# D Eb E F F# G Ab A Bb B').split()[n%12]
    return name[0],name.count('#')-name.count('b'),n//12-1
def sub(par,tag,txt=None,**kw):
    e=E.SubElement(par,tag,{k.replace('_','-'):str(v) for k,v in kw.items()})
    if txt is not None:e.text=str(txt)
    return e
def direction(m,kind,value,staff=0,place='above',**attr):
    d=sub(m,'direction',placement=place)
    dt=sub(d,'direction-type')
    if kind=='dynamics':sub(sub(dt,kind),value)
    elif kind=='metronome':
        met=sub(dt,kind);sub(met,'beat-unit','quarter');sub(met,'per-minute',value)
    elif kind=='wedge':sub(dt,kind,type=value,number=1)
    else:sub(dt,kind,value,**attr)
    if staff:sub(d,'staff',staff)
    if kind=='metronome':sub(d,'sound',tempo=value)
def subdivision(edge):
    if not edge:return 1
    if all(j%18==0 for j in edge):return 2
    if all(j%12==0 for j in edge):return 3
    if all(j%9==0 for j in edge):return 4
    if all(j%6==0 for j in edge):return 6
    if all(j%4==0 for j in edge):return 9
    raise ValueError(edge)
def rhythm(k,tag,row,reduction=False):
    """Clip key/pedal overlap. Preserve onset, pitch and the next player's entry."""
    total=BARS[k]*108
    result=[[] for _ in range(BARS[k])]
    if not row:return result
    by={e.t:e for e in row}
    assert len(by)==len(row) and min(by)>=0 and max(by)<total,(tag,k)
    edges=[0,total]
    for j,e in enumerate(row):
        t=e.t
        limit=row[j+1].t if j+1<len(row) else total
        if k==10:d=e.end-t
        else:
            raw=e.end-t
            step=grid(k,tag)
            if step==4 and reduction:step=12
            if t%36==0 and raw>=31 and tag not in ('flute','clarinet','celesta'):step=36
            if raw>=60 and t%36==0:step=36
            if tag in ('high','low','inner','pizz'):raw=min(raw,18)
            if k==6 and tag in ('piano','harp','celesta') and raw<=17:raw=12;step=12
            if k==6 and reduction and tag=='piano' and t%12==0:raw=12;step=12
            d=max(step,round(raw/step)*step)
            if 0<=limit-t-d<=min(11,step*.55):d=limit-t
            if d>=36 and (t+d)%36 and limit-t>=d:
                d=max(6,round((t+d)/36)*36-t)
            if k==8 and t%6==0 and d>12 and abs(round((t+d)/36)*36-t-d)<=6:
                d=max(6,round((t+d)/36)*36-t)
        e=Hit(t,e.ns,min(t+d,limit),e.vel,e.accent,e.grace)
        by[t]=e
        edges.extend([t,e.end])
    points=sorted(set(edges))
    for t,u in zip(points,points[1:]):
        while t<u:
            stop=min(u,t-t%108+108)
            result[t//108].append((t%108,stop-t,by.get(points[__import__('bisect').bisect_right(points,t)-1])))
            t=stop
    return result
def tokenize(events,start):
    if not events or not any(a[2] for a in events):return []
    edges=[x for x,_,_ in events if x%36]
    divs=[subdivision([x%36 for x in edges if x//36==j]) for j in range(3)]
    out=[]
    for a,d,e in events:
        end=a+d
        while a<end:
            beat=a//36;u=divs[beat]
            if u==1:
                length=36
                while a+length<end and (a+length)//36<3 and divs[(a+length)//36]==1:length+=36
                if e is None and length==72 and a!=0:length=36
                out.append((a,length,e,['','quarter','half','half'][length//36],length==108,None))
                a+=length;continue
            limit=min(end,(beat+1)*36)
            if u==6:limit=min(limit,(a//18+1)*18)
            step=36//u
            qty=(limit-a)//step
            size=next(v for v in (8,6,4,3,2,1) if v<=qty)
            code={2:8,3:8,4:16,6:16,9:32}[u]
            denom=code//(size if size not in (3,6) else size*2//3)
            typ={1:'whole',2:'half',4:'quarter',8:'eighth',16:'16th',32:'32nd'}[denom]
            out.append((a,step*size,e,typ,size in (3,6),u))
            a+=step*size
    assert sum(t[1] for t in out)==108
    return out


def key_attrs(m,k,b,tag,num):
    fifths=written_key(k,b)+(2 if tag=='clarinet' else 0)
    if b==1 or written_key(k,b)!=written_key(k,b-1):
        a=sub(m,'attributes')
        if b==1:sub(a,'divisions',36)
        key=sub(a,'key');sub(key,'fifths',fifths)
        if b==1:
            tm=sub(a,'time');sub(tm,'beats',3);sub(tm,'beat-type',4)
            if num==2:sub(a,'staves',2)
            for j in range(num):
                c=sub(a,'clef',**({'number':j+1} if num==2 else {}))
                sig=PARTS[tag][2] if j==0 else 'F'
                sub(c,'sign',sig);sub(c,'line',{'G':2,'C':3,'F':4}[sig])
            if PARTS[tag][3]:
                tr=sub(a,'transpose')
                if tag=='clarinet':sub(tr,'diatonic',-1);sub(tr,'chromatic',-2)
                else:sub(tr,'diatonic',0);sub(tr,'chromatic',0);sub(tr,'octave-change',1 if tag=='celesta' else -1)
    return fifths
def note_pitch(n,p,fifths,offset):
    s,a,o=spell(p+offset,fifths)
    pitch_node=sub(n,'pitch');sub(pitch_node,'step',s)
    if a:sub(pitch_node,'alter',a)
    sub(pitch_node,'octave',o)
def events_xml(m,k,b,tag,tokens,voice,num,fifths,slurs):
    def staff(n):
        if num==2:sub(n,'staff',voice)
    if not tokens:
        n=sub(m,'note');sub(n,'rest',measure='yes');sub(n,'duration',108)
        sub(n,'voice',voice);staff(n);return
    tr=PARTS[tag][3]
    for i,(a,d,e,typ,dotted,u) in enumerate(tokens):
        at=(b-1)*108+a
        attack=e is not None and e.t==at
        if u==6 and d==18:
            u=2;typ='eighth';dotted=False
        length=18 if u==6 else 36
        tup=u in (3,6,9)
        if attack:
            for q in e.grace:
                n=sub(m,'note');sub(n,'grace',slash='yes');note_pitch(n,q,fifths,tr)
                sub(n,'voice',voice);sub(n,'type','eighth');sub(n,'stem','up');staff(n)
        ns=e.ns if e else (None,)
        for j,q in enumerate(ns):
            n=sub(m,'note')
            if j:sub(n,'chord')
            if q is None:sub(n,'rest')
            else:note_pitch(n,q,fifths,tr)
            sub(n,'duration',d)
            ties=[]
            if e and e.t<at:ties.append('stop')
            if e and e.end>at+d:ties.append('start')
            for t in ties:sub(n,'tie',type=t)
            sub(n,'voice',voice);sub(n,'type',typ)
            if dotted:sub(n,'dot')
            if tup:
                tm=sub(n,'time-modification')
                sub(tm,'actual-notes',9 if u==9 else 3);sub(tm,'normal-notes',8 if u==9 else 2)
                sub(tm,'normal-type',{3:'eighth',6:'16th',9:'32nd'}[u])
            staff(n)
            depths={'eighth':1,'16th':2,'32nd':3}
            if not j and q is not None and typ in depths:
                def nearby(idx):
                    if idx<0 or idx>=len(tokens):return 0
                    loc,dd,hit,kind,_,unit=tokens[idx]
                    if not hit or loc//length!=a//length:return 0
                    return depths.get('eighth' if unit==6 and dd==18 else kind,0)
                left=nearby(i-1);right=nearby(i+1)
                for level in range(1,depths[typ]+1):
                    value='continue' if min(left,right)>=level else 'begin' if right>=level else 'end' if left>=level else None
                    if value:sub(n,'beam',value,number=level)
            no=sub(n,'notations')
            for t in ties:sub(no,'tied',type=t)
            if not j:
                if tup:
                    if a%length==0:sub(no,'tuplet',type='start',number=1,show_number='actual',bracket='yes' if any(not hit or kind=='quarter' for pos,_,hit,kind,_,_ in tokens if pos//length==a//length) else 'no')
                    if (a+d)%length==0:sub(no,'tuplet',type='stop',number=1)
                if attack and voice==1 and at in slurs:sub(no,'slur',number=1,type=slurs[at])
                if attack and e.accent:sub(sub(no,'articulations'),'tenuto')
                if at+d==108*BARS[k] and q is not None:sub(no,'fermata','normal')
                if attack and tag=='piano' and max(ns)-min(ns)>12:sub(no,'arpeggiate')
            if not len(no):n.remove(no)
def phrasing(k,tag,lines):
    slurs={}
    if tag in ('flute','clarinet') or k==10:
        for j,g in groupby(lines[0],lambda z:z.t//(108 if k==10 else 216)):
            hits=list(g)
            if k==10 and j not in [1,3,4,6,9,10,12,13,16,27,28,30,32,33,36,37,38,40,45,46,48,49,51,54,56,58,62,65,66,69,72,73,74]:continue
            run=[]
            def finish():
                if len(run)>1:slurs[run[0].t]='start';slurs[run[-1].t]='stop'
            for h in hits:
                if run and h.t-run[-1].end>25:finish();run=[]
                run.append(h)
            finish()
    return slurs
def dynamics(k,tag,parts):
    if k==10:
        return ({1:'mp',6:'mf',9:'p',10:'mp',16:'mf',19:'f',27:'p',28:'mp',35:'p',37:'mp',43:'p',46:'mp',52:'mf',55:'f',61:'ff',64:'mf',70:'mp',73:'p',78:'pp',81:'ppp'},
                {3:('crescendo',6),7:('diminuendo',9),13:('crescendo',16),24:('diminuendo',27),32:('diminuendo',35),40:('diminuendo',43),49:('crescendo',52),58:('crescendo',61),67:('diminuendo',70),75:('diminuendo',77)})
    by=defaultdict(list)
    for line in parts:
        for h in line:by[1+h.t//108].append(h.vel)
    dyn={};wed={};last=-10;prev=None;value=None
    for b,ls in sorted(by.items()):
        v=.55*max(ls)+.45*sum(ls)/len(ls)
        mark=['pp','p','mp','mf','f','ff'][sum(v>=n for n in (31,44,56,69,82))]
        if prev is None or b-prev>=8 or (b-last>=5 and abs(v-value)>9 and mark!=dyn[last]):
            dyn[b]=mark
            if prev and b-prev<=2 and b-last>=4 and abs(v-value)>=13 and sum(j in by for j in (b-2,b-1))==2:
                wed[b-2]=('crescendo' if v>value else 'diminuendo',b)
            last=b;value=v
        prev=b
    return dyn,wed
def make_part(score,k,tag,lines,ident,top,solo,reduction=False):
    p=sub(score,'part',id=ident)
    n=len(lines)
    vv=[rhythm(k,tag,line,reduction) for line in lines]
    dyn,wedge=dynamics(k,tag,lines)
    stops={b for _,b in wedge.values()}
    slurs=phrasing(k,tag,lines)
    for m0 in range(BARS[k]):
        b=m0+1
        m=sub(p,'measure',number=b)
        fifths=key_attrs(m,k,b,tag,n)
        if top:
            if b in CUES[k]:
                playing=any(hit for seq in vv for _,__,hit in seq[m0])
                if b!=1 and ((b-1)%9==0 or (solo and not playing)):direction(m,'rehearsal',str(b))
                if b==1 or not solo or playing or tag=='piano':
                    direction(m,'words',CUES[k][b].strip(),font_style='italic')
            if b==1 or b in TEMPI.get(k,{}):direction(m,'metronome',TEMPI.get(k,{}).get(b,BPM[k]))
        if b==min(dyn) and tag in TECH:direction(m,'words',TECH[tag],font_style='italic')
        if tag=='piano' and b==1:direction(m,'words','con pedale' if k!=7 else 'dolce',place='below',staff=2,font_style='italic')
        if k==10 and b in (46,55,77):
            direction(m,'words',{46:'m.s. cantando',55:'m.d. in rilievo',77:'senza pedale'}[b],place='below',staff=2,font_style='italic')
        if b in stops:direction(m,'wedge','stop',1 if n>1 else 0,'below')
        if b in dyn:direction(m,'dynamics',dyn[b],1 if n>1 else 0,'below')
        if b in wedge:direction(m,'wedge',wedge[b][0],1 if n>1 else 0,'below')
        for j,measures in enumerate(vv):
            if j:sub(sub(m,'backup'),'duration',108)
            tokens=tokenize(measures[m0],m0*108)
            events_xml(m,k,b,tag,tokens,j+1,n,fifths,slurs)
        if b==BARS[k]:sub(sub(m,'barline',location='right'),'bar-style','light-heavy')
def xml(k,parts,dest,reduction=False):
    root=E.Element('score-partwise',version='4.0')
    sub(sub(root,'work'),'work-title','What Remains')
    sub(root,'movement-number',f'{k:02}')
    sub(root,'movement-title',f'What Remains   /   {k:02}')
    info=sub(root,'identification');enc=sub(info,'encoding');sub(enc,'software','What Remains • score edition')
    defs=sub(root,'defaults');scale=sub(defs,'scaling')
    sub(scale,'millimeters',7);sub(scale,'tenths',40)
    pl=sub(root,'part-list')
    strings=[tag for tag in parts if tag in ('violin','high','inner','bow','low','viola','cello','pizz','bass')]
    for j,(tag,lines) in enumerate(parts.items()):
        if len(strings)>1 and tag==strings[0]:
            bracket=sub(pl,'part-group',type='start',number=1)
            sub(bracket,'group-symbol','bracket');sub(bracket,'group-barline','yes')
        long,short,_,_,program=PARTS[tag]
        ident=f'P{j+1}'
        z=sub(pl,'score-part',id=ident)
        sub(z,'part-name',long);sub(z,'part-abbreviation',short)
        ins=sub(z,'score-instrument',id=ident+'-I1');sub(ins,'instrument-name',long)
        md=sub(z,'midi-instrument',id=ident+'-I1');sub(md,'midi-channel',j+1+(j>=9));sub(md,'midi-program',program)
        if len(strings)>1 and tag==strings[-1]:sub(pl,'part-group',type='stop',number=1)
        make_part(root,k,tag,lines,ident,j==0,len(parts)==1,reduction)
    E.indent(root,'  ')
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n'+E.tostring(root,encoding='utf-8')+b'\n')


def reduce_piano(k,parts):
    """Two-hand performing version. Retain the lead and answer it from the ensemble."""
    if k==10:return parts
    if k==6:
        # Unite exactly the 2,187 tones shared between the three keyboards/plucked voices.
        melody=[50,57,62,60,65,67,69,57]
        pool=defaultdict(list)
        for tag in ('piano','harp','celesta'):
            for e in parts[tag][0]:pool[e.t].append(e)
        right=[]
        for i in range(2187):
            note=melody[sum(i//(3**j)%3==1 for j in range(7))]
            candidate=next(h for h in pool[12*i] if note in h.ns)
            right.append(Hit(12*i,(note,),12*i+12,candidate.vel,i==1093))
        left=list(parts['piano'][1])
        for tag in ('bass','cello','viola'):
            for h in parts[tag][0]:
                if any(e.t-18<h.end and h.t-18<e.end for e in left):continue
                if h.t%36 or h.end-h.t<60:continue
                n=h.ns[0]
                while n>47:n-=12
                left.append(Hit(h.t,(n,),h.end,h.vel-7))
        return {'piano':[right,sorted(left,key=lambda e:e.t)]}
    lh={};rh={}
    def add(hand,h,ns,t=None,shift=0):
        if t is None:t=h.t
        if not ns or t in hand:return
        hand[t]=Hit(t,tuple(sorted(ns)),max(t+6,h.end+t-h.t),h.vel+shift,h.accent)
    def limit(ns,lo,hi):
        pitches=[]
        for n in ns:
            while n<lo:n+=12
            while n>hi:n-=12
            pitches.append(n)
        return sorted(set(pitches))
    if 'piano' in parts:
        for hand,line in zip((rh,lh),parts['piano']):
            for h in line:
                ns=h.ns
                if max(ns)-min(ns)>12:
                    ns=(min(ns)+12,max(ns)) if hand is rh else (min(ns),max(ns)-12)
                add(hand,h,ns)
    if k==4:
        for tag,hand in [('high',rh),('low',lh),('bow',lh),('inner',rh)]:
            for h in parts[tag][0]:
                ns=limit(h.ns,55,81) if hand is rh else limit(h.ns,35,54)
                if h.t in hand:
                    old=hand[h.t];comb=tuple(sorted(set(old.ns+tuple(ns))))
                    if max(comb)-min(comb)<=12:old.ns=comb
                    continue
                add(hand,h,ns)
    else:
        # The cello of 07 is a second melody. Give it the lower staff.
        for tag in {1:['pizz','cello','viola'],2:['cello','steel','viola'],3:['pizz','cello','viola'],
                    5:['pizz','cello','viola'],7:['cello'],8:['pizz','cello','viola'],9:['bass','cello','viola']}[k]:
            for h in parts[tag][0]:
                gap=11 if k==7 else 24
                if any(abs(t-h.t)<gap for t in lh):continue
                if k in (1,9) and any(abs(t-h.t)<=18 for t in lh):continue
                if k!=7 and any(0<h.t-t<35 and e.end>h.t for t,e in lh.items()):continue
                ns=limit(h.ns,31,56 if k==7 else 52)
                add(lh,h,ns,shift=-4)
        priority={1:['harp','violin'],2:['violin','pan','viola'],3:['flute','harp','violin'],
                  5:['clarinet','violin','harp'],7:[],8:['flute','violin','harp'],9:['flute','violin','celesta']}[k]
        for tag in priority:
            for h in parts[tag][0]:
                t=h.t if h.t%6==0 else 12*round(h.t/12)
                ns=limit(h.ns,55,86)
                if t in rh:
                    e=rh[t];comb=tuple(sorted(set(ns+list(e.ns))))
                    if tag in ('flute','clarinet','violin') and len(comb)<=2 and max(comb)-min(comb)<=10 and e.end-t>16:
                        e.ns=comb
                    continue
                gap=11 if k in (1,3,5,9) else 16
                if any(abs(t-u)<gap or (u<t<e.end-12 and t-u<34) for u,e in rh.items()):continue
                if max([abs(ns[-1]-e.ns[-1]) for u,e in rh.items() if abs(t-u)<=13] or [0])>12:continue
                if k==1 and any(abs(t-u)<=12 and abs(ns[-1]-e.ns[-1])>10 for u,e in rh.items()):continue
                add(rh,h,ns,t,-3 if tag=='harp' else 0)
    # Keep the thumbs clear if an added bass anchor crosses an alternating figure.
    for t,h in sorted(lh.items()):
        if k in (1,9) and t%36 and min(h.ns)>53:
            for u,y in lh.items():
                if 0<abs(t-u)<=12 and y.ns[0]<min(h.ns)-15 and y.ns[0]<=40:
                    y.ns=tuple(n+12 for n in y.ns)
    # Thin octave collisions without changing the lead.
    for t,e in lh.items():
        above=[min(x.ns) for u,x in rh.items() if abs(u-t)<10]
        while above and max(e.ns)>=min(above) and min(e.ns)>=33:e.ns=tuple(n-12 for n in e.ns)
    return {'piano':[[z[t] for t in sorted(z)] for z in (rh,lh)]}
def compact_rests(file,k):
    doc=E.parse(file);p=doc.find('part');bars=p.findall('measure')
    start=0
    while start<len(bars):
        def blank(j):return bars[j].find('note/pitch') is None
        if not blank(start):start+=1;continue
        end=start+1
        while end<len(bars) and blank(end) and not bars[end].findall('direction') and not bars[end].findall('attributes'):end+=1
        if end-start>=2:
            attrs=bars[start].find('attributes')
            if attrs is None:
                attrs=E.Element('attributes');bars[start].insert(0,attrs)
            sub(sub(attrs,'measure-style'),'multiple-rest',end-start)
        start=end
    E.indent(doc,space='  ')
    file.write_bytes(file.read_bytes().split(b'<score-partwise',1)[0]+E.tostring(doc.getroot(),encoding='utf-8')+b'\n')
def build():
    for k in [10,*range(1,10)]:
        parts=from_source(k)
        xml(k,parts,OUT/f'full/{k:02}.musicxml')
        for tag,line in parts.items():
            dest=OUT/f'parts/{k:02}/{tag}.musicxml'
            xml(k,{tag:line},dest)
            if k!=10:compact_rests(dest,k)
        reduction=reduce_piano(k,parts)
        xml(k,reduction,OUT/f'piano/{k:02}.musicxml',True)
        print(f'{k:02} | {len(parts)} parts | {BARS[k]} bars')
if __name__=='__main__':build()
