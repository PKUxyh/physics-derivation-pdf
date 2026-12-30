"""Check actual internal PDF GoTo destinations. Optional dependency: pypdf."""
from pathlib import Path
import sys

def verify(path):
    from pypdf import PdfReader
    pdf=PdfReader(str(path))
    dests=pdf.named_destinations
    pages={p.indirect_reference.idnum for p in pdf.pages}
    count=0
    for page_no,page in enumerate(pdf.pages,1):
        for ref in page.get('/Annots',[]):
            annot=ref.get_object()
            if annot.get('/Subtype')!='/Link':
                continue
            act=annot.get('/A',{})
            if act and act.get('/S')!='/GoTo':
                raise ValueError(f'Page {page_no}: nonlocal action {act.get("/S")}')
            dest=act.get('/D',annot.get('/Dest'))
            if isinstance(dest,list):
                ok=bool(dest) and getattr(dest[0],'idnum',None) in pages
            else:
                ok=dest in dests and pdf.get_destination_page_number(dests[dest]) in range(len(pdf.pages))
            if not ok:
                raise ValueError(f'Page {page_no}: unresolved destination {dest}')
            count+=1
    return count

if __name__=='__main__':
    print(verify(Path(sys.argv[1])),'internal PDF links validated')
