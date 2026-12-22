"""Publish reviewed chapters after the downloadable editions are closed."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

from lxml import html

from article_text import extract

MANIFEST = Path(__file__).with_name('approved-articles.json')
PLAUSIBLE = 'https://analytics.hellebo.de/js/script.file-downloads.outbound-links.js'
OBSERVER = 'https://analytics.hellebo.de/reading/v1.js'
ADDRESS = re.compile(r'https://vg[a-z0-9]{1,10}\.met\.vgwort\.de/na/[a-f0-9]{32}')
ENDPOINT = re.compile(rb'(?:[\w.-]+\.)?met\.vgwort\.de|vgwort[-_]pixel\s*:', re.I)
BODY = re.compile(rb'<body(?=[\s>])[^>]*>', re.I)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def reading_tag(url, image):
    return (
        '<noscript data-reading="' + url + '">'
        '<img src="' + image + '" width="1" height="1" alt="" loading="eager" '
        'fetchpriority="high" style="position:absolute!important;left:-9999px;top:0;width:1px;height:1px" '
        'referrerpolicy="strict-origin-when-cross-origin"></noscript>'
        '<script data-reading-load>(function(){'
        'var n=document.currentScript.previousElementSibling,t=document.createElement("template");'
        't.innerHTML=n.textContent;var img=t.content.querySelector("img");'
        'if(location.href.split("#")[0]===n.dataset.reading){'
        'img.referrerPolicy="no-referrer-when-downgrade";}'
        'n.after(img);})();</script>'
    ).encode()


def reviewed_images(root):
    """Reuse only the published URLs that match the signed review."""
    records = json.loads(MANIFEST.read_text())['articles']
    images = {}
    for path, record in records.items():
        require(re.fullmatch(r'sec-ch-[a-z0-9-]+\.html', path), 'Invalid chapter path')
        matches = ADDRESS.findall((root / path).read_text())
        require(len(matches) == 1 and digest(matches[0]) == record['image_sha256'],
                'Review the published image for ' + path)
        images[path] = matches[0]
    return images


def publish(root, slug, images, *, check=False):
    """Check all pages before changing any of them. Never mark a new chapter by default."""
    plan = json.loads(MANIFEST.read_text())
    domain = 'cttir.github.io/' + slug
    site = 'https://' + domain + '/'
    records = plan['articles']
    chapters = set(plan['readings'])
    require(site == plan['site'] and set(records) <= chapters, 'Review chapter inventory')
    require(chapters == {p.name for p in root.glob('sec-ch-*.html')}, 'Chapter inventory changed')
    require(set(images) == set(records) and len(set(images.values())) == len(records),
            'Missing or duplicate image assignment')
    data, lines, frequency = {}, {}, Counter()
    for page in sorted(root.rglob('*.html')):
        raw = page.read_bytes()
        path = page.name
        if page.parent != root:
            require(not ENDPOINT.search(raw) and b'analytics.hellebo.de' not in raw,
                    'Unexpected measurement in ' + str(page))
            continue
        require(not page.is_symlink(), 'Unexpected symlink in ' + path)
        doc = html.fromstring(raw, parser=html.HTMLParser(encoding='UTF-8', no_network=True))
        trackers = doc.xpath('//head/script[contains(@src, "analytics.hellebo.de")]')
        require([node.get('src') for node in trackers] == [PLAUSIBLE, OBSERVER]
                and trackers[0].get('data-domain') == domain
                and trackers[1].get('referrerpolicy') == 'no-referrer'
                and all('defer' in node.attrib for node in trackers)
                and len(doc.xpath('//script[contains(@src, "analytics.hellebo.de")]')) == 2,
                'Check website statistics in ' + path)
        blocks = doc.find_class('publication-links')
        require(len(blocks) == 1 and set(plan['links']) <= set(blocks[0].xpath('.//a/@href')),
                'Missing publication links in ' + path)
        if path == plan['imprint']:
            text = doc.xpath('string(//*[@id="vg-wort"])')
            require('Plausible' in text and '400 days' in text
                    and ('This edition contains no VG WORT counting images.' in text) == (not records)
                    and (not records or 'METIS' in text), 'Check privacy notice')
        expected = int(check and path in records)
        require(len(ENDPOINT.findall(raw)) == expected and raw.count(b'data-reading-load') == expected
                and raw.count(b'data-reading=') == expected, 'Unexpected image in ' + path)
        data[path] = raw
        if path in chapters:
            require(re.fullmatch(r'sec-ch-[a-z0-9-]+\.html', path), 'Invalid chapter path')
            _, paragraphs, reason = extract(raw, site + path)
            require(not reason, 'Review chapter structure in ' + path)
            lines[path] = paragraphs
            frequency.update(set(paragraphs))
    require(plan['imprint'] in data and plan['imprint'] not in chapters, 'Missing imprint')
    updated = {}
    for path, record in records.items():
        text = ' '.join(s for s in lines[path] if frequency[s] < 3)
        require(len(text) == record['characters'] and len(text) > 1800
                and digest(text) == record['sha256'], 'Review changed text in ' + path)
        image = images[path]
        require(ADDRESS.fullmatch(image) and digest(image) == record['image_sha256'],
                'Unverified article image for ' + path)
        body = BODY.search(data[path])
        require(body and body.end() <= data[path].find(b'<main'), 'Missing opening body in ' + path)
        pos = body.end()
        tag = reading_tag(site + path, image)
        if check:
            require(data[path].startswith(tag, pos), 'Check image placement in ' + path)
        else:
            updated[path] = data[path][:pos] + tag + data[path][pos:]
    for book in root.rglob('*.epub'):
        with ZipFile(book) as archive:
            for name in archive.namelist():
                if name.endswith(('.html', '.xhtml')):
                    raw = archive.read(name)
                    require(not ENDPOINT.search(raw) and b'analytics.hellebo.de/' not in raw,
                            'Unexpected measurement in ' + book.name)
    for path, raw in updated.items():
        (root / path).write_bytes(raw)
    print(f'Checked {len(data)} online pages and {len(records)} chapter images.')
