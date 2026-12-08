#!/usr/bin/env python3
"""Read-only GLB metadata and HTML dependency preflight; Python 3.8+, stdlib only.

Exit 0: report generated (may include warnings). Exit 2: unreadable/malformed input.
Neither mode executes input, fetches URIs, validates appearance, or proves runtime QA.
"""
import argparse
import json
import re
import struct
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


def object_at(items, index, label):
    if not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < len(items):
        raise ValueError('Invalid {} index: {}'.format(label, index))
    value = items[index]
    if not isinstance(value, dict):
        raise ValueError('{} must contain objects'.format(label))
    return value


def count_at(accessors, index):
    count = object_at(accessors, index, 'accessor').get('count', 0)
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError('Invalid accessor count')
    return count


def glb_report(path):
    raw = path.read_bytes()
    if len(raw) < 20:
        raise ValueError('GLB too short')
    magic, version, declared = struct.unpack_from('<4sII', raw)
    if magic != b'glTF' or version != 2 or declared != len(raw):
        raise ValueError('Expected GLB 2 with exact declared byte length')
    chunks, cursor = [], 12
    while cursor < len(raw):
        if cursor + 8 > len(raw):
            raise ValueError('Truncated chunk header')
        length, kind = struct.unpack_from('<II', raw, cursor)
        start, end = cursor + 8, cursor + 8 + length
        if length % 4 or end > len(raw):
            raise ValueError('Chunk alignment/length is invalid')
        chunks.append((kind, raw[start:end]))
        cursor = end
    if chunks[0][0] != 0x4E4F534A or sum(k == 0x4E4F534A for k, _ in chunks) != 1:
        raise ValueError('GLB requires a unique first JSON chunk')
    document = json.loads(chunks[0][1].decode('utf-8').rstrip())
    if not isinstance(document, dict) or document.get('asset', {}).get('version') != '2.0':
        raise ValueError('Expected a glTF 2.0 asset object')
    accessors = document.get('accessors', [])
    meshes = document.get('meshes', [])
    nodes = document.get('nodes', [])
    warnings, primitives = [], []
    for mi, model in enumerate(meshes):
        for pi, primitive in enumerate(model.get('primitives', [])):
            attrs = primitive.get('attributes', {})
            vertices = count_at(accessors, attrs['POSITION']) if 'POSITION' in attrs else None
            entries = count_at(accessors, primitive['indices']) if 'indices' in primitive else vertices
            mode = primitive.get('mode', 4)
            triangles = None
            if entries is not None:
                if mode == 4:
                    triangles = entries // 3
                    if entries % 3:
                        warnings.append('Triangle primitive has a non-multiple-of-3 count')
                elif mode in (5, 6):
                    triangles = max(0, entries - 2)
            primitives.append({'mesh': mi, 'primitive': pi, 'mode': mode,
                               'position_entries': vertices, 'triangles_from_counts': triangles,
                               'attributes': sorted(attrs),
                               'material': primitive.get('material'),
                               'extensions': sorted(primitive.get('extensions', {}))})
    node_details = []
    for ni, node in enumerate(nodes):
        for child in node.get('children', []):
            object_at(nodes, child, 'node')
        if 'mesh' in node:
            object_at(meshes, node['mesh'], 'mesh')
        node_details.append({'index': ni, 'name': node.get('name'), 'mesh': node.get('mesh'),
                             'children': node.get('children', []),
                             'transform': {k: node[k] for k in ('matrix', 'translation', 'rotation', 'scale') if k in node},
                             'extensions': sorted(node.get('extensions', {}))})
    uris = []
    def walk(value, location=''):
        if isinstance(value, dict):
            for key, item in value.items():
                loc = location + '/' + key
                if key == 'uri' and isinstance(item, str):
                    uris.append({'location': loc, 'kind': 'embedded' if item.lower().startswith('data:') else 'external',
                                 'uri': item if not item.lower().startswith('data:') else 'data:[omitted]'})
                else:
                    walk(item, loc)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, location + '/' + str(index))
    walk(document)
    used = document.get('extensionsUsed', [])
    required = document.get('extensionsRequired', [])
    requirements = []
    for ext, setup in [('KHR_draco_mesh_compression', 'DRACOLoader + matching decoder'),
                       ('EXT_meshopt_compression', 'MeshoptDecoder'),
                       ('KHR_texture_basisu', 'KTX2Loader + matching transcoder + capability detection')]:
        if ext in used or ext in required:
            requirements.append({'extension': ext, 'runtime_setup': setup})
    if any(u['kind'] == 'external' for u in uris):
        warnings.append('External URI detected: GLB is not a closed standalone asset')
    if any(p['triangles_from_counts'] is None for p in primitives):
        warnings.append('Some primitives are non-triangular or have unknown counts')
    return {'mode': 'glb', 'file': path.name, 'bytes': len(raw),
            'scope': 'Metadata preflight, not Khronos validation or visual/pivot/animation verification',
            'counts': {k: len(document.get(k, [])) for k in ('scenes', 'nodes', 'meshes', 'materials', 'textures', 'images', 'animations', 'skins')},
            'mesh_definition_triangles_known': sum(p['triangles_from_counts'] or 0 for p in primitives),
            'count_limit': 'Mesh definitions only; excludes scene instancing, GPU instances and render passes. No decompression or world bounds.',
            'nodes': node_details, 'primitives': primitives,
            'materials': [{'name': m.get('name'), 'alphaMode': m.get('alphaMode', 'OPAQUE'),
                           'doubleSided': m.get('doubleSided', False), 'extensions': sorted(m.get('extensions', {}))}
                          for m in document.get('materials', [])],
            'animations': [{'name': a.get('name'), 'channels': len(a.get('channels', [])),
                            'target_nodes': sorted({c['target']['node'] for c in a.get('channels', []) if 'node' in c.get('target', {})})}
                           for a in document.get('animations', [])],
            'extensions_used': used, 'extensions_required': required,
            'decoder_requirements': requirements, 'uris': uris, 'warnings': warnings}


def uri_kind(value):
    value = value.strip()
    if not value or value.startswith('#'):
        return 'inline'
    lower = value.lower()
    if lower.startswith('data:'):
        return 'embedded'
    if lower.startswith('blob:'):
        return 'runtime-object-url-review'
    if lower.startswith(('javascript:', 'about:')):
        return 'runtime-review'
    if value.startswith('//') or urlsplit(value).scheme:
        return 'external'
    return 'relative-file'


class ResourceParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.resources, self.navigation, self.dynamic, self.css = [], [], [], []
        self.in_style = False

    def add(self, tag, attr, value):
        kind = uri_kind(value)
        self.resources.append({'tag': tag, 'attribute': attr, 'kind': kind,
                               'value': value[:220] if kind != 'embedded' else 'data:[omitted]',
                               'line': self.getpos()[0]})

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'style':
            self.in_style = True
        for attr in ('src', 'poster', 'data', 'background', 'xlink:href'):
            if attrs.get(attr):
                self.add(tag, attr, attrs[attr])
        if attrs.get('href'):
            if tag == 'a':
                self.navigation.append({'href': attrs['href'], 'line': self.getpos()[0]})
            elif tag != 'base':
                self.add(tag, 'href', attrs['href'])
        if tag == 'base':
            self.dynamic.append({'kind': 'base-url', 'value': attrs.get('href', ''), 'line': self.getpos()[0]})
        if attrs.get('srcset'):
            self.dynamic.append({'kind': 'srcset-review', 'value': attrs['srcset'][:220], 'line': self.getpos()[0]})
        if tag == 'script' and attrs.get('type') == 'importmap':
            self.dynamic.append({'kind': 'importmap-review', 'line': self.getpos()[0]})
        if attrs.get('srcdoc'):
            self.dynamic.append({'kind': 'iframe-srcdoc-review', 'line': self.getpos()[0]})
        if attrs.get('style'):
            self.css.append(attrs['style'])
        if tag in ('object', 'embed', 'iframe'):
            self.dynamic.append({'kind': 'embedded-document-review', 'line': self.getpos()[0]})

    def handle_data(self, data):
        if self.in_style:
            self.css.append(data)

    def handle_endtag(self, tag):
        if tag == 'style':
            self.in_style = False


def html_report(path):
    source = path.read_text(encoding='utf-8-sig')
    parser = ResourceParser()
    parser.feed(source)
    parser.close()
    for css in parser.css:
        for match in re.finditer(r'url\(\s*([\'"]?)(.*?)\1\s*\)', css, re.I | re.S):
            parser.add('css', 'url', match.group(2))
        for match in re.finditer(r'@import\s+([\'"])(.*?)\1', css, re.I | re.S):
            parser.add('css', '@import', match.group(2))
    patterns = {'js-import': r'\bimport\s*(?:\(|[\'"]|[^;\n]{0,140}\bfrom\s*[\'"])',
                'js-export-from': r'\bexport\s+[^;\n]{0,140}\bfrom\s*[\'"]',
                'network-or-loader': r'\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|Worker|SharedWorker|importScripts)\s*\(|\.load(?:Async)?\s*\(',
                'decoder-path': r'\b(?:setDecoderPath|setTranscoderPath)\s*\('}
    hints = []
    for kind, pattern in patterns.items():
        matches = list(re.finditer(pattern, source))
        if matches:
            hints.append({'kind': kind, 'occurrences': len(matches),
                          'sample_lines': [source.count('\n', 0, m.start()) + 1 for m in matches[:12]]})
    unclosed = [r for r in parser.resources if r['kind'] not in ('embedded', 'inline')]
    return {'mode': 'html', 'file': path.name, 'bytes': path.stat().st_size,
            'scope': 'Static hints only; inline libraries may contain unused loaders. Dynamic concatenation, CSS escapes and generated URLs can evade detection.',
            'static_resources': parser.resources, 'navigation_links_not_runtime_dependencies': parser.navigation,
            'dynamic_markup_review': parser.dynamic, 'script_review_hints': hints,
            'nonembedded_resource_count': len(unclosed),
            'status': 'review-required' if unclosed or hints or parser.dynamic else 'no-static-dependencies-found-runtime-unverified',
            'runtime_verified': False, 'file_url_verified': False, 'offline_verified': False}


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode', choices=['glb', 'html'])
    ap.add_argument('input', type=Path)
    ap.add_argument('--output', type=Path, help='Optional UTF-8 JSON report; input is never modified')
    args = ap.parse_args()
    try:
        if args.output and args.output.resolve() == args.input.resolve():
            raise ValueError('Output must not overwrite the input')
        report = glb_report(args.input) if args.mode == 'glb' else html_report(args.input)
        result = json.dumps(report, ensure_ascii=False, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(result + '\n', encoding='utf-8')
            print(str(args.output))
        else:
            print(result)
        return 0
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, struct.error, RecursionError) as exc:
        print(json.dumps({'error': str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
