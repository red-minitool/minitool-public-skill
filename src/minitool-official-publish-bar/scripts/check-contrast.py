#!/usr/bin/env python3
"""Check a chosen palette against the supplied design assets, without selecting a theme."""

import argparse
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


DESIGN = Path(__file__).resolve().parent.parent / 'assets' / 'design'
COMPONENT = DESIGN.parent / 'publish-bar'
TOKENS = json.loads((DESIGN / 'tokens.resolved.json').read_text())
RULE = json.loads((DESIGN / 'rules.json').read_text())['contrast']


def color(value):
    if value in TOKENS and TOKENS[value]['type'] == 'color':
        token = TOKENS[value]['value']
        if token['colorSpace'] != 'srgb':
            raise ValueError('Only sRGB colors are supported')
        result = [*token['components'], token['alpha']]
    elif re.fullmatch(r'#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?', value):
        result = [int(value[i:i + 2], 16) / 255 for i in range(1, len(value), 2)]
        if len(result) == 3:
            result.append(1.0)
    else:
        raise ValueError('Use an existing color token or #RRGGBB / #RRGGBBAA')
    if len(result) != 4 or not all(0 <= x <= 1 for x in result):
        raise ValueError('Invalid sRGB channels or alpha')
    return result


def luminance(rgb):
    linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
    return sum(a * b for a, b in zip(linear, [0.2126, 0.7152, 0.0722]))


def contrast(foreground, background):
    composite = [f * foreground[3] + b * (1 - foreground[3]) for f, b in zip(foreground[:3], background[:3])]
    high, low = sorted([luminance(composite), luminance(background[:3])], reverse=True)
    return (high + 0.05) / (low + 0.05)


def icon_colors(path):
    # The supplied icons use plain filled paths; fail rather than guess for other SVGs.
    root = ET.parse(path).getroot()
    if any(k in root.attrib for k in ['opacity', 'style', 'filter']):
        raise ValueError('Unsupported SVG root styling')
    paints = []
    for element in root:
        if element.tag.rsplit('}', 1)[-1] != 'path' or any(k in element.attrib for k in ['style', 'filter', 'stroke']):
            raise ValueError('Unsupported SVG paint structure')
        fill = {'black': '#000000', 'white': '#FFFFFF'}.get(element.get('fill'), element.get('fill', ''))
        rgba = color(fill)
        rgba[3] *= float(element.get('fill-opacity', 1)) * float(element.get('opacity', 1))
        if not 0 <= rgba[3] <= 1:
            raise ValueError('Invalid SVG opacity')
        paints.append(rgba)
    if not paints:
        raise ValueError('SVG has no visible paths')
    return paints


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--surface', required=True, help='Opaque background token or hex')
    parser.add_argument('--auxiliary', required=True, choices=['light', 'dark'], help='Chosen text/icon variant')
    parser.add_argument('--publish', required=True, help='Chosen publish text and outline token or hex')
    args = parser.parse_args()
    try:
        surface = color(args.surface)
        if surface[3] != 1:
            raise ValueError('Supply the actual opaque surface after compositing')
        if RULE['operator'] != '>':
            raise ValueError('Unsupported design contrast operator')
        threshold = RULE['minimumRatio']
        auxiliary = color('color.ink-' + args.auxiliary)
        publish = color(args.publish)
        checks = []

        def record(name, paints):
            ratio = min(contrast(paint, surface) for paint in paints)
            checks.append({'item': name, 'ratio': ratio, 'pass': ratio > threshold})

        record('auxiliary-text', [auxiliary])
        for icon in ['save', 'upload']:
            path = COMPONENT / 'icons' / f'{icon}-{args.auxiliary}.svg'
            record(icon + '-icon', icon_colors(path))
        record('publish-text', [publish])
        record('publish-outline', [publish])
        passed = all(check['pass'] for check in checks)
        output = {'scope': 'palette-only', 'surface': surface, 'auxiliary': args.auxiliary,
                  'publish': publish, 'operator': '>', 'minimumRatio': threshold,
                  'checks': checks, 'pass': passed}
        if not passed:
            output['publishFallbackContrasts'] = {
                name: contrast(color('color.' + name), surface) for name in ['black', 'white']}
            output['note'] = 'No changes applied. Resolve failed items; do not change original SVG alpha.'
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0 if passed else 1
    except (ValueError, KeyError, ET.ParseError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    sys.exit(main())
