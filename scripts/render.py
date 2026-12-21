"""Render the book, its exercises and the distribution files from the same sources."""
from pathlib import Path
import shutil,json,re,subprocess,sys,html,os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
dest=root/'docs'
def run(*args):
    subprocess.run(args,check=True)
slug=re.search('book_filename: "([^"]+)"',Path('_bookdown.yml').read_text())[1]
dest.mkdir(exist_ok=True)
for fmt in ['bs4_book','epub_book','pdf_book']:
    run('Rscript','--vanilla','-e',f'options(tinytex.install_packages=FALSE,tinytex.tlmgr_update=FALSE); bookdown::render_book("index.Rmd",output_format="bookdown::{fmt}",quiet=TRUE)')
for src in ['labs','style','images']:
    shutil.copytree(src,dest/src,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.html','*.tex','*.csl'))
for src in ('preamble.tex','provenance.tex','titlepage.tex','header.html','after-body.html','vancouver.csl'):
    (dest/'style'/src).unlink(missing_ok=True)
(dest/'.nojekyll').touch()
run(sys.executable,'scripts/build-download-manifest.py')
for page in dest.glob('*.html'):
    t=page.read_text()
    t=re.sub(r"""<script\b[^>]*\bsrc=["']https://kit\.fontawesome\.com/[^"']+["'][^>]*>\s*</script>""",'',t,flags=re.I)
    t=re.sub(r'<script src="https://cdnjs.cloudflare.com/ajax/libs/[^/]+/[^/]+/([^"]+)"[^>]*></script>',r'<script src="style/vendor/\1"></script>',t)
    if '<main' in t:
        panel='<nav aria-label="Book downloads" class="book-downloads"><a href="'+slug+'.pdf">Entire book (PDF)</a> · <a href="'+slug+'.epub">Entire book (EPUB)</a>'
        if page.name.startswith('sec-ch-'):
            chapter=next(p for p in Path('chapters').glob('*.Rmd') if '#'+page.stem+'}' in p.read_text())
            n=int(chapter.name[:2])
            d=dest/'downloads'/'chapters'
            d.mkdir(exist_ok=True,parents=True)
            title=chapter.read_text().split(' {#')[0][2:]
            for fmt in ['pdf','epub']:
                output=d/(page.stem+'.'+fmt)
                args=['pandoc','-f','markdown','--standalone','--metadata','title='+title,'--metadata','author=R. Heller','--metadata','lang=en-GB','--metadata','date=2026-12-21','-o',str(output)]
                if fmt=='pdf':args+=['--pdf-engine=xelatex','--include-in-header=style/preamble.tex','--lua-filter=scripts/wrap-inline-code.lua','-V','geometry:margin=26mm']
                else:args+=['--css=style/style.css','--epub-cover-image=images/cover.png']
                text=chapter.read_text().split('\n',1)[1]
                subprocess.run(args,input=text,text=True,check=True)
                panel+=' · <a href="downloads/chapters/'+output.name+'">Chapter '+str(n)+' ('+fmt.upper()+')</a>'
        panel+='</nav>'
        t=re.sub(r'(<main\b.*?<h1(?: [^>]*)?>.*?</h1>)',lambda m:m[1]+panel,t,count=1,flags=re.S)
    if page.name=='404.html':
        t=t.replace('</main>','<p class="page-provenance">R. Heller · Date: 2026-12-21 · Last changed: 2026-12-21</p></main>')
    page.write_text('\n'.join(s.rstrip() for s in t.splitlines()).rstrip()+'\n')
run(sys.executable,'scripts/check-book.py','docs','--book',slug)
run(sys.executable,'scripts/validate.py')
