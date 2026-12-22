"""Check results, local assets, code blocks and all published editions."""
from pathlib import Path
from publish_articles import publish, reviewed_images
import os,json,csv,subprocess,re,zipfile,tempfile,shutil
from pypdf import PdfReader
os.chdir(Path(__file__).resolve().parents[1])
slug = re.search('book_filename: "([^"]+)"', Path('_bookdown.yml').read_text())[1]
publish(Path('docs'), slug, reviewed_images(Path('docs')), check=True)
chapters=sorted(Path('chapters').glob('*.Rmd'))
assert len(chapters)==12
with tempfile.TemporaryDirectory() as d:
    d=Path(d)
    for n,ch in enumerate(chapters,1):
        lab=Path('labs')/str(n)
        assert all((lab/name).stat().st_size>0 for name in ['comparison.csv','observations.csv','calculation.csv','comparison.png'])
        code=re.findall(r'(?ms)^' + chr(96)*3+'r\n(.*?)^'+chr(96)*3,ch.read_text())
        assert len(code)==2,ch
        for txt in code:
            (d/'check.R').write_text(txt)
            subprocess.run(['Rscript','--vanilla','-e','invisible(parse("check.R"))'],cwd=d,check=True)
        subprocess.run(['Rscript','--vanilla',str((lab/'calculation.R').resolve())],cwd=d,check=True,stdout=subprocess.DEVNULL)
        result=next(d.glob('*.csv'))
        assert result.read_bytes()==(lab/'calculation.csv').read_bytes(),ch
        result.unlink()
        doc=Path('docs')/('sec-ch-'+ch.stem+'.html')
        assert doc.exists() and 'data-lab=' in doc.read_text(),ch
for ext in ['pdf','epub']:
    files=list(Path('docs').glob('*.'+ext))+list(Path('docs/downloads/chapters').glob('*.'+ext))
    assert len(files)==13
    for p in files:
        if ext=='pdf':
            doc=PdfReader(p)
            assert len(doc.pages)>=2,p
        else:
            with zipfile.ZipFile(p) as z:
                assert z.testzip() is None and z.read('mimetype')==b'application/epub+zip'
links=list(csv.DictReader(open('labs/tutorials.csv')))
assert len(links)==len(set(a['URL'] for a in links))
assert all(a['URL'] in Path('docs/sec-resources.html').read_text()for a in links)
print('Verified twelve chapters and',len(links),'tutorial links')
