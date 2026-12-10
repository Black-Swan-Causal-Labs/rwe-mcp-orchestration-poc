import sys, docx
from docx.document import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
d = docx.Document(sys.argv[1]); out=[]
for el in d.element.body.iterchildren():
    tag = el.tag.split('}')[1]
    if tag == 'p':
        t = Paragraph(el, d).text.strip()
        if t: out.append(t)
    elif tag == 'tbl':
        tb = Table(el, d); out.append('[TABLE]')
        for r in tb.rows:
            cells=[]; prev=None
            for c in r.cells:
                if c._tc is prev: continue
                prev=c._tc; cells.append(' | '.join(p.text.strip() for p in c.paragraphs if p.text.strip()))
            out.append('\t'.join(cells))
        out.append('[/TABLE]')
open(sys.argv[2],'w').write('\n'.join(out)+'\n')
