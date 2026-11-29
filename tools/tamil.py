"""Compile Tamil lyric clusters into glyphs the Q2's character renderer can draw.

Keep the private-use assignments in sync with Q2 Pod's patch/tamil.c.
"""
import json
import subprocess
from unicodedata import category

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

MARK = 0xE7FF
SUFFIXES = ('', *map(chr, (*range(0xBBE, 0xBC3), *range(0xBC6, 0xBC9), *range(0xBCA, 0xBCE))))


def clusters(cmap):
    for base in range(0xB80, 0xC00):
        if base not in cmap or category(chr(base)) == 'Cn':
            continue
        suffixes = SUFFIXES if 0xB95 <= base <= 0xBB9 else ('',)
        for i, sign in enumerate(suffixes):
            yield 0xE800 + 16 * (base - 0xB80) + i, chr(base) + sign
    for i, sign in enumerate(SUFFIXES):
        yield 0xE7E0 + i, 'க்ஷ' + sign
    yield 0xE7F0, 'ஸ்ரீ'
    yield 0xE7F1, 'ஶ்ரீ'
    yield MARK, 'அ'


def add_tamil(pack, source):
    tamil = TTFont(source)
    glyphs = tamil.getGlyphSet()
    order = tamil.getGlyphOrder()
    scale = pack['head'].unitsPerEm / tamil['head'].unitsPerEm
    entries = list(clusters(tamil.getBestCmap()))
    shaped = subprocess.run(
        ['hb-shape', '--no-glyph-names', '--output-format=json', '--direction=ltr',
         '--script=taml', '--language=ta', '--text-file=-', str(source)],
        input=''.join(text + '\n' for _, text in entries), encoding='utf-8',
        capture_output=True, check=True,
    ).stdout.splitlines()

    glyf, metrics = pack['glyf'], pack['hmtx']
    names = list(pack.getGlyphOrder())
    mapping = {}
    for (code, text), line in zip(entries, shaped, strict=True):
        pen = TTGlyphPen(None)
        x = 0
        for position in json.loads(line):
            glyph_id = position['g']
            if not glyph_id or position['ay']:
                raise ValueError(f'Cannot build Tamil glyph for {text!r}')
            outline = DecomposingRecordingPen(glyphs)
            glyphs[order[glyph_id]].draw(outline)
            outline.replay(TransformPen(pen, (scale, 0, 0, scale,
                                               (x + position['dx']) * scale,
                                               position['dy'] * scale)))
            x += position['ax']
        name = f'tamil{code:04X}'
        glyph = glyf[name] = pen.glyph()
        glyph.recalcBounds(glyf)
        if not getattr(glyph, 'numberOfContours', 0):
            raise ValueError(f'No outline for Tamil glyph {text!r}')
        metrics[name] = (0 if code == MARK else round(x * scale), glyph.xMin)
        mapping[code] = name
        names.append(name)

    pack.setGlyphOrder(names)
    for table in pack['cmap'].tables:
        if table.isUnicode():
            table.cmap.update(mapping)
