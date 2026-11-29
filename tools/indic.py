"""Tamil and Devanagari syllables shaped at build time, a glyph each, for Q2 Pod's lyrics page: its font engine
(stb_truetype) draws a code point a glyph and reads no OpenType layout. The codes and the q2DV table are in Q2 Pod's
docs/internals.md (Tamil and Hindi lyrics); its patch/script.c reads them."""
import json
import struct
import subprocess
from unicodedata import category, normalize

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

TAMIL_MARK = 0xE7FF  # ink and no advance: the firmware's sign that the font has the Tamil glyphs
TAMIL_SUFFIXES = ('', *map(chr, (*range(0xBBE, 0xBC3), *range(0xBC6, 0xBC9), *range(0xBCA, 0xBCE))))
DEVA_CODE = 0xF0000
VIRAMA = '्'
JOINERS = '‌‍'
VOWELS = ('', *'ािीुूृॄॅेैॉोौ')
NASALS = ('', *'ँंः')
# In addition to the productive reph and rakar below, cover conjuncts common in Hindi.
# A conjunct outside this set can still be drawn with its visible halant.
CONJUNCTS = '''
क्क क्त क्न क्म क्य क्व क्ष ख्य ग्ग ग्ध ग्न ग्म ग्य घ्न घ्य ङ्क ङ्ख ङ्ग ङ्घ
च्च च्छ च्य ज्ज ज्झ ज्ञ ज्य झ्य ञ्च ञ्छ ञ्ज ञ्झ ट्ट ट्य ठ्ठ ड्ड ड्ढ ड्य ढ्ढ ण्ट ण्ठ ण्ड ण्ढ ण्ण ण्य
त्त त्थ त्न त्म त्य त्व थ्य द्ग द्घ द्द द्ध द्न द्भ द्म द्य द्व ध्न ध्म ध्य ध्व
न्क न्त न्थ न्द न्ध न्न न्म न्य न्व प्त प्न प्प प्म प्य प्ल फ्त फ्ल फ्य ब्ज ब्द ब्ब ब्य ब्ल
भ्य भ्व म्न म्प म्ब म्भ म्म म्य म्ल य्य ल्क ल्ट ल्ड ल्प ल्ब ल्म ल्य ल्ल व्व व्य व्ह
श्च श्न श्म श्य श्ल श्व ष्क ष्ट ष्ठ ष्ण ष्प ष्म ष्य स्क स्त स्थ स्न स्प स्फ स्म स्य स्ल स्व स्स
ह्ण ह्न ह्म ह्य ह्ल ह्व क्त्र क्ष्ण क्ष्म क्ष्य त्त्र न्त्र न्द्र न्ध्र म्प्र ष्ट्र स्त्र स्प्र स्थ्य
'''.split()


def shaped(source, script, language, texts):
    """Each text as HarfBuzz shapes it in source: its glyphs' (id, dx, dy, advance), in source's units."""
    lines = subprocess.run(
        ['hb-shape', '--no-glyph-names', '--output-format=json', '--direction=ltr',
         f'--script={script}', f'--language={language}', '--text-file=-', str(source)],
        input=''.join(text + '\n' for text in texts), encoding='utf-8', capture_output=True, check=True,
    ).stdout.splitlines()
    out = []
    for text, line in zip(texts, lines, strict=True):
        parts = json.loads(line)
        if any(not part['g'] or part['ay'] for part in parts):
            raise ValueError(f'Cannot shape {text!r}')
        out.append([(part['g'], part['dx'], part['dy'], part['ax']) for part in parts])
    return out


def source(path, pack):
    """The font at path's glyph set, glyph order, cmap, and scale to pack's units."""
    face = TTFont(path)
    return face.getGlyphSet(), face.getGlyphOrder(), face.getBestCmap(), pack['head'].unitsPerEm / face['head'].unitsPerEm


def draw(glyphs, name, pen, scale, dx=0, dy=0):
    """glyphs' name onto pen, its components drawn out, scaled and moved by dx, dy (pack units)."""
    outline = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(outline)
    outline.replay(TransformPen(pen, (scale, 0, 0, scale, dx, dy)))


def tamil_clusters(cmap):
    """(code, text) of each Tamil glyph: U+E800 + 16 * a character's place in the block, a consonant's vowels and
    pulli after it; க்ஷ and its vowels from U+E7E0, ஸ்ரீ and ஶ்ரீ U+E7F0 and U+E7F1; TAMIL_MARK."""
    for base in range(0xB80, 0xC00):
        if base not in cmap or category(chr(base)) == 'Cn':
            continue
        suffixes = TAMIL_SUFFIXES if 0xB95 <= base <= 0xBB9 else ('',)
        for i, sign in enumerate(suffixes):
            yield 0xE800 + 16 * (base - 0xB80) + i, chr(base) + sign
    for i, sign in enumerate(TAMIL_SUFFIXES):
        yield 0xE7E0 + i, 'க்ஷ' + sign
    yield 0xE7F0, 'ஸ்ரீ'
    yield 0xE7F1, 'ஶ்ரீ'
    yield TAMIL_MARK, 'அ'


def add_tamil(pack, path):
    """Each Tamil cluster from the font at path into pack, an outline glyph at its code."""
    glyphs, order, cmap, scale = source(path, pack)
    entries = list(tamil_clusters(cmap))
    glyf, metrics = pack['glyf'], pack['hmtx']
    names = list(pack.getGlyphOrder())
    mapping = {}
    for (code, text), parts in zip(entries, shaped(path, 'taml', 'ta', [t for _, t in entries]), strict=True):
        pen = TTGlyphPen(None)
        x = 0
        for gid, dx, dy, advance in parts:
            draw(glyphs, order[gid], pen, scale, (x + dx) * scale, dy * scale)
            x += advance
        name = f'tamil{code:04X}'
        glyph = glyf[name] = pen.glyph()
        glyph.recalcBounds(glyf)
        if not getattr(glyph, 'numberOfContours', 0):
            raise ValueError(f'No outline for Tamil glyph {text!r}')
        metrics[name] = (0 if code == TAMIL_MARK else round(x * scale), glyph.xMin)
        mapping[code] = name
        names.append(name)
    pack.setGlyphOrder(names)
    for table in pack['cmap'].tables:
        if table.isUnicode():
            table.cmap.update(mapping)


def deva_key(text):
    """text's q2DV key: each character less U+0900, ZWNJ and ZWJ 128 and 129."""
    return bytes(128 + JOINERS.index(ch) if ch in JOINERS else ord(ch) - 0x900 for ch in text)


def syllables(cmap):
    """The Devanagari syllables q2DV lists, decomposed, in key order: each letter, each consonant (nukta ones too)
    with each vowel sign and nasal, CONJUNCTS, reph and rakar forms with their vowel signs and anusvara, and each base
    with a halant, alone or before a ZWNJ or ZWJ."""
    letters = {chr(cp) for cp in range(0x904, 0x980) if cp in cmap and category(chr(cp)) == 'Lo'}
    consonants = {normalize('NFD', ch) for ch in letters if 0x915 <= ord(ch) <= 0x939 or
                  0x958 <= ord(ch) <= 0x95F}
    bases = consonants | set(CONJUNCTS)
    bases |= {'र्' + ch for ch in consonants} | {ch + '्र' for ch in consonants}
    entries = {normalize('NFD', chr(cp)) for cp in cmap if 0x900 <= cp < 0x980}
    entries |= {ch + sign + nasal for ch in consonants for sign in VOWELS for nasal in NASALS}
    entries |= {ch + sign + nasal for ch in bases - consonants for sign in VOWELS for nasal in ('', 'ं')}
    entries |= {ch + sign + 'ँ' for ch in bases - consonants for sign in ('', 'ा', 'ु', 'ू', 'ो', 'ौ')}
    entries |= {ch + VIRAMA + joiner for ch in bases for joiner in ('', *JOINERS)}
    entries |= {ch + nasal for ch in letters if normalize('NFD', ch) not in consonants for nasal in NASALS}
    entries = {normalize('NFD', text) for text in entries}
    return sorted(entries, key=deva_key)


def add_devanagari(pack, path):
    """Each syllable from the font at path into pack, a glyph of components (one simple glyph a source glyph) per
    distinct shaping, from DEVA_CODE in a format 12 cmap, and the q2DV table mapping them."""
    glyphs, order, cmap, scale = source(path, pack)
    entries = syllables(cmap)
    glyf, metrics = pack['glyf'], pack['hmtx']
    names = list(pack.getGlyphOrder())
    components, ligatures, mapping = {}, {}, {}
    records, offsets, codes = bytearray(), [0], []
    for text, signature in zip(entries, map(tuple, shaped(path, 'deva', 'hi', entries)), strict=True):
        if signature not in ligatures:
            pen = TTGlyphPen(components)
            x = 0
            for gid, dx, dy, advance in signature:
                name = f'devaPart{gid}'
                if name not in components:
                    simple = TTGlyphPen(None)
                    draw(glyphs, order[gid], simple, scale)
                    component = glyf[name] = simple.glyph()
                    component.recalcBounds(glyf)
                    metrics[name] = (0, getattr(component, 'xMin', 0))
                    components[name] = component
                    names.append(name)
                if components[name].numberOfContours:
                    pen.addComponent(name, (1, 0, 0, 1, round((x + dx) * scale), round(dy * scale)))
                x += advance
            index = len(ligatures)
            name = f'deva{index}'
            glyph = glyf[name] = pen.glyph()
            glyph.recalcBounds(glyf)
            metrics[name] = (round(x * scale), getattr(glyph, 'xMin', 0))
            mapping[DEVA_CODE + index] = name
            names.append(name)
            ligatures[signature] = index
        codes.append(ligatures[signature])
        encoded = deva_key(text)
        if len(encoded) > 12:
            raise ValueError(f'Devanagari key too long for {text!r}')
        records.extend(encoded)
        offsets.append(len(records))

    if len(ligatures) > 0x4000 or len(records) > 0xFFFF:
        raise ValueError('Devanagari map exceeds the firmware format')
    pack.setGlyphOrder(names)
    # stb uses the last supported Unicode cmap. Include all existing scripts in format 12.
    full = CmapSubtable.newSubtable(12)
    full.platformID, full.platEncID, full.language = 3, 10, 0
    full.cmap = {**pack.getBestCmap(), **mapping}
    pack['cmap'].tables.append(full)
    # q2DV v1: version, record count, count+1 offsets, count glyph indices, sorted key bytes.
    index = newTable('q2DV')
    words = [1, len(codes), *offsets, *codes]
    index.data = struct.pack(f'>{len(words)}H', *words) + records
    pack['q2DV'] = index
