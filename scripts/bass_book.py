from pathlib import Path
import pymupdf as fitz
root=Path(__file__).resolve().parents[1]
pdf=root/'pdf'
d=fitz.open()
toc=[]
for n in [1,3,5,6,8,9]:
 k=f'{n:02}'
 p=pdf/'parts'/k/('pizz.pdf' if n not in (6,9) else 'bass.pdf')
 toc.append([1,k+'    /    '+('Pizzicato' if n not in (6,9) else 'Arco'),len(d)+1])
 with fitz.open(p) as doc:d.insert_pdf(doc)
d.set_toc(toc)
d.set_metadata({'title':'What Remains    /    Double bass    /    Reading edition 02'})
d.save(pdf/'Double bass.pdf',garbage=4,deflate=True);d.close()
