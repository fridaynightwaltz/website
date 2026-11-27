#!/usr/bin/env python3
"""List the local files needed by index.shtml, including SSI and CSS dependencies."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = 'https://fridaynightwaltz.com/'
HOSTS = {'fridaynightwaltz.com', 'www.fridaynightwaltz.com'}
INCLUDE = re.compile(r'<!--\s*#include\s+(file|virtual)\s*=\s*[\"\']([^\"\']+)[\"\']\s*-->', re.I)


def expand(root, relative, included=None, stack=()):
    if relative in stack:
        raise ValueError('Circular SSI include: ' + relative)
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('SSI include outside site: ' + relative)
    if included is not None:
        included.add(relative)
    source = path.read_text(encoding='utf-8')
    def replace(match):
        kind, target = match.groups()
        base = '/' if kind.lower() == 'virtual' else '/' + relative
        child = unquote(urlsplit(urljoin(base, target)).path).lstrip('/')
        return expand(root, child, included, stack + (relative,))
    return INCLUDE.sub(replace, source)


def css_urls(source):
    source = re.sub(r'/\*.*?\*/', '', source, flags=re.S)
    for match in re.finditer(r'url\(\s*[\"\']?([^\"\')]+)[\"\']?\s*\)|@import\s+[\"\']([^\"\']+)', source, re.I):
        yield (match.group(1) or match.group(2)).strip()


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.in_style = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ('href', 'src', 'poster', 'background', 'xlink:href'):
            if attrs.get(key):
                self.urls.append(attrs[key])
        if tag == 'object' and attrs.get('data'):
            self.urls.append(attrs['data'])
        if attrs.get('srcset'):
            self.urls.extend(item.strip().split()[0] for item in attrs['srcset'].split(',') if item.strip())
        self.urls.extend(css_urls(attrs.get('style', '')))
        if tag == 'style':
            self.in_style = True
    def handle_endtag(self, tag):
        if tag == 'style':
            self.in_style = False
    def handle_data(self, data):
        if self.in_style:
            self.urls.extend(css_urls(data))


def collect(root):
    root = root.resolve()
    included, visited, missing = set(), set(), set()
    queue = ['index.shtml']
    while queue:
        relative = queue.pop()
        if relative in visited:
            continue
        visited.add(relative)
        included.add(relative)
        path = root / relative
        urls = []
        if path.suffix.lower() in ('.shtml', '.html', '.htm', '.svg'):
            parser = References()
            parser.feed(expand(root, relative, included))
            urls = parser.urls
        elif path.suffix.lower() == '.css':
            urls = list(css_urls(path.read_text()))
        for raw in urls:
            url = urlsplit(urljoin(ORIGIN + relative, raw))
            if url.scheme not in ('https', 'http') or url.netloc.lower() not in HOSTS:
                continue
            child = unquote(url.path).lstrip('/')
            target = root / child
            if target.is_dir():
                for index in ('index.html', 'index.htm', 'index.shtml'):
                    if (target / index).is_file():
                        child = (Path(child) / index).as_posix()
                        target = root / child
                        break
            if not target.resolve().is_relative_to(root):
                raise ValueError('Reference outside site: ' + raw)
            if target.is_file():
                queue.append(child)
            else:
                missing.add((relative, raw))
    # Apache configuration is an implicit dependency, rather than a clickable link.
    for relative in list(included):
        for directory in (root / relative).parents:
            if not directory.is_relative_to(root):
                break
            config = directory / '.htaccess'
            if config.is_file():
                included.add(config.relative_to(root).as_posix())
    return sorted(included), sorted(missing)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--null', action='store_true')
    args = parser.parse_args()
    files, missing = collect(args.root)
    for page, url in missing:
        print(f'Missing local reference in {page}: {url}', file=sys.stderr)
    separator = '\0' if args.null else '\n'
    sys.stdout.write(separator.join(files) + separator)
