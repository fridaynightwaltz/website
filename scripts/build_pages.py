#!/usr/bin/env python3
"""Build GitHub Pages output with Python 3.9+ and no third-party packages."""

import argparse
from pathlib import Path
import re
import shutil


ROOT = Path(__file__).resolve().parent.parent
HTML = {'.shtml', '.html', '.htm'}
ASSETS = {'.css', '.js', '.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp',
          '.ico', '.pdf', '.woff', '.woff2', '.ttf', '.mp3', '.mp4', '.webm'}
INCLUDE = re.compile(r'<!--\s*#include\s+(file|virtual)\s*=\s*([\"\'])(.*?)\2\s*-->', re.I)
SSI = re.compile(r'<!--\s*#', re.I)


def expand(path, root, stack=()):
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError(f'Include outside site: {path}')
    if path in stack:
        raise ValueError(f'Circular include: {path}')
    source = path.read_text(encoding='utf-8')

    def include(match):
        kind, _, target = match.groups()
        base = root if kind.lower() == 'virtual' else path.parent
        child = base / (target.lstrip('/') if kind.lower() == 'virtual' else target)
        return expand(child, root, stack + (path,))

    result = INCLUDE.sub(include, source)
    if SSI.search(result):
        raise ValueError(f'Unsupported or malformed SSI directive in {path}')
    return result


def build(root, output):
    root, output = root.resolve(), output.resolve()
    if root == output or root.is_relative_to(output):
        raise ValueError('Output must not be the source directory or its parent')
    # Refuse to overwrite existing output; this avoids stale files and accidental deletion.
    if output.exists():
        raise ValueError(f'Output already exists; choose an empty destination: {output}')
    files = []
    destinations = set()
    for path in sorted(root.rglob('*')):
        relative = path.relative_to(root)
        if any(part.startswith('.') or part in {'scripts', 'tests', '__pycache__', '_site'}
               for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f'Symlinks are not supported: {relative}')
        if not path.is_file() or path.suffix.lower() not in HTML | ASSETS:
            continue
        destination = relative
        if destination in destinations:
            raise ValueError(f'Duplicate output path: {destination}')
        destinations.add(destination)
        files.append((path, destination))
    if not {Path('index.html'), Path('index.shtml')} & destinations:
        raise ValueError('Missing home page')
    output.mkdir(parents=True)
    for path, relative in files:
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix.lower() in HTML:
            destination.write_text(expand(path, root), encoding='utf-8')
        else:
            shutil.copyfile(path, destination)
    # Pages needs index.html for directory requests; keep index.shtml for old links.
    if Path('index.html') not in destinations:
        shutil.copyfile(output / 'index.shtml', output / 'index.html')
        destinations.add(Path('index.html'))
    (output / '.nojekyll').touch()
    print(f'Built {len(destinations)} files in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / '_site')
    args = parser.parse_args()
    build(ROOT, args.output)
