"""Compare the written parts, measure durations, ties and acoustic pitches with the event files."""
from score import BARS, OUT, E, Counter, PARTS, from_source, read, reduce_piano
from fractions import Fraction
import sys

def expected(lines):
    return Counter((i,h.t,n,grace) for i,line in enumerate(lines,1) for h in line
                   for grace,notes in [(False,h.ns),(True,h.grace)] for n in notes)

def verify(file,k,parts):
    doc=E.parse(file)
    assert len(doc.findall('part'))==len(parts)
    for p,(tag,lines) in zip(doc.findall('part'),parts.items()):
        where=(file.name,tag)
        assert len(p.findall('measure'))==BARS[k],where
        shift=int(p.findtext('measure/attributes/transpose/chromatic','0'))+12*int(p.findtext('measure/attributes/transpose/octave-change','0'))
        assert shift=={'bass':-12,'pizz':-12,'clarinet':-2,'celesta':12}.get(tag,0),where
        actual=Counter()
        ties={}
        for b,m in enumerate(p.findall('measure')):
            assert int(m.attrib['number'])==b+1
            t=last=0
            voices=Counter()
            for n in m:
                if n.tag=='backup':
                    t-=int(n.findtext('duration'))
                    assert t==0
                    continue
                if n.tag!='note':continue
                dur=int(n.findtext('duration','0'))
                grace=n.find('grace') is not None
                voice=int(n.findtext('voice'))
                if n.find('chord') is None:
                    last=t;t+=dur;voices[voice]+=dur
                if not grace and n.find('type') is not None:
                    d=Fraction({'quarter':36,'half':72,'eighth':18,'16th':9,'32nd':4.5}[n.findtext('type')])
                    if n.find('dot') is not None:d*=Fraction(3,2)
                    d*=Fraction(int(n.findtext('time-modification/normal-notes','1')),int(n.findtext('time-modification/actual-notes','1')))
                    assert d==dur,(where,b,d,dur)
                q=n.find('pitch')
                if q is None:continue
                pitch=12*(1+int(q.findtext('octave')))+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[q.findtext('step')]+int(q.findtext('alter','0'))+shift
                kinds=[u.attrib['type'] for u in n.findall('tie')]
                at=b*108+last
                key=(voice,pitch)
                if 'stop' in kinds:assert ties.pop(key)==at,(where,b,key)
                else:actual[voice,at,pitch,grace]+=1
                if 'start' in kinds:
                    assert key not in ties
                    ties[key]=at+dur
            assert voices=={j:108 for j in range(1,len(lines)+1)},(where,b,voices)
        assert not ties
        want=expected(lines)
        assert want==actual,(where,(want-actual).most_common(3),(actual-want).most_common(3))

def main():
    nn=nf=np=0
    for k in range(1,11):
        parts=from_source(k)
        rows=read(k)['voices']
        for tag,lines in parts.items():
            src=rows[tag]+(rows.get('left',[]) if tag=='piano' else [])
            a=Counter(v[1] for v in src)
            b=Counter(n for _,_,n,_ in expected(lines).elements())
            assert a==b,(k,tag,a-b,b-a)
            nn+=sum(a.values())
            verify(OUT/f'parts/{k:02}/{tag}.musicxml',k,{tag:lines})
            np+=1
        verify(OUT/f'full/{k:02}.musicxml',k,parts)
        verify(OUT/f'piano/{k:02}.musicxml',k,reduce_piano(k,parts))
        nf+=2+len(parts)
    print(f'{nn} source notes, {sum(BARS)} bars, {np} individual parts, {nf} verified MusicXML files')
    assert nf==len(list(OUT.rglob('*.musicxml')))
    if len(sys.argv)>1:
        from lxml import etree
        schema=etree.XMLSchema(etree.parse(sys.argv[1]))
        for f in OUT.rglob('*.musicxml'):schema.assertValid(etree.parse(str(f)))
        print('MusicXML schema validation passed')
if __name__=='__main__':main()
