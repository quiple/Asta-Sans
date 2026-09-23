"""Test real Astr layout with empty outlines: python -m unittest discover -s tests."""
from copy import deepcopy
from io import BytesIO, StringIO
from pathlib import Path
import re
import sys
import unittest

import glyphsLib
import uharfbuzz as hb
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.feaLib.parser import Parser
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from glyphsLib.builder.features import _to_ufo_features

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sources'))
import sync_inter as sync


def source_font():
    root = sync.DEFAULT_FONT_SOURCE
    font = glyphsLib.loads((root / 'fontinfo.plist').read_text())
    for path in (root / 'glyphs').glob('*.glyph'):
        text = path.read_text()
        name = re.search(r'^glyphname = (.+);', text, re.M)[1].strip('"')
        glyph = glyphsLib.GSGlyph(name)
        match = re.search(r'^unicode = (.+);', text, re.M)
        if match:
            glyph.unicodes = [f'{int(u):04X}' for u in re.findall(r'\d+', match[1])]
        font.glyphs.append(glyph)
    return font


def compile_font(font):
    order = ['.notdef'] + [g.name for g in font.glyphs if g.name != '.notdef']
    builder = FontBuilder(int(font.upm), isTTF=True)
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap({int(u, 16): g.name for g in font.glyphs for u in g.unicodes})
    builder.setupGlyf({name: TTGlyphPen(None).glyph() for name in order})
    builder.setupHorizontalMetrics({name: (500, 0) for name in order})
    builder.setupHorizontalHeader(ascent=1000, descent=-200)
    builder.setupNameTable({'familyName': 'Astr delimiter test', 'styleName': 'Regular'})
    builder.setupOS2()
    builder.setupPost()
    addOpenTypeFeaturesFromString(builder.font, _to_ufo_features(font, master=font.masters[0]))
    output = BytesIO()
    builder.font.save(output)
    return builder.font, output.getvalue()


class DelimitersTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = source_font()
        cls.tt, cls.data = compile_font(cls.source)
        cls.font = hb.Font(hb.Face(cls.data))

    def shape(self, text, **features):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {'calt': True, **features})
        return [self.tt.getGlyphName(g.codepoint) for g in buf.glyph_infos]

    def brackets(self, text, expected, **features):
        names = self.shape(text, **features)
        self.assertEqual([g for g in names if g.startswith(('paren', 'bracket', 'brace'))], expected, text)

    def test_reported_strings(self):
        for text in ['Beneath the Virtual Sky (2025 Version)', '가상의 하늘 아래 (2025년 버전)',
                     '뉴다이렉션(New Directions)에서', '한글(Hangul)', '(New Directions)']:
            self.brackets(text, ['parenleft', 'parenright'])
        for text in ['(Hangul)', '(BLUE)', '(한글)']:
            self.brackets(text, ['parenleft.case', 'parenright.case'])

    def test_lengths(self):
        for opening, closing, left, right in [('(', ')', 'parenleft', 'parenright'),
                ('[', ']', 'bracketleft', 'bracketright'), ('{', '}', 'braceleft', 'braceright')]:
            for length in [1, 2, 6, 7, 11, 32, 64, 256, 1024]:
                for first, last in [('A', 'a'), ('a', 'B'), ('한', '글')]:
                    suffix = '.case' if first != 'a' and length <= 6 else ''
                    self.brackets(opening + first + last * (length - 1) + closing,
                                  [left + suffix, right + suffix])

    def test_nested_adjacent_and_unpaired(self):
        self.brackets('(aB) (BLUE)', ['parenleft', 'parenright', 'parenleft.case', 'parenright.case'])
        self.brackets('((BLUE))', ['parenleft', 'parenleft.case', 'parenright.case', 'parenright'])
        self.brackets('(BLUE [A])', ['parenleft', 'bracketleft.case', 'bracketright.case', 'parenright'])
        self.brackets('(a :-)', ['parenleft', 'parenright'])
        self.brackets('(A :-)', ['parenleft.case', 'parenright.case'])
        self.brackets('(ABC', ['parenleft'])
        self.brackets('ABC)', ['parenright'])

    def test_other_punctuation(self):
        for text in ['(BLUE) — WASURE', '〈연기와 블루〉 — 와스레란네요', '길 — ‘망할!’이라고']:
            self.assertIn('emdash.case', self.shape(text))
        self.assertIn('hyphen.case', self.shape('한-A'))
        for text in ['한-a', 'A-a']:
            self.assertIn('hyphen', self.shape(text))

    def test_explicit_case(self):
        for text in ['(2025 Version)', '(New Directions)', '(abc)', '(한글)']:
            self.brackets(text, ['parenleft.case', 'parenright.case'], case=True)

    def test_regeneration(self):
        font = deepcopy(self.source)
        original = font.features['calt'].code
        prefixes = [(p.name, p.code) for p in font.featurePrefixes]
        sync._extend_inter_contextual_case(font)
        self.assertEqual(original, font.features['calt'].code)
        self.assertEqual(prefixes, [(p.name, p.code) for p in font.featurePrefixes])
        # Exercise the same prefix restoration/replacement used by init-astr.
        incoming = deepcopy(font)
        for prefix in list(incoming.featurePrefixes):
            if prefix.name == sync.DELIMITER_PREFIX:
                incoming.featurePrefixes.remove(prefix)
        state = deepcopy(font.userData[sync.SYNC_STATE_KEY])
        sync._restore_layout(font, state)
        sync._replace_layout(font, incoming, state)
        path = sync.INTER_CACHE / 'src/features/calt.fea'
        classes = '\n'.join(f'@{c.name} = [{c.code}];' for c in font.classes)
        parsed = Parser(StringIO(classes + '\nfeature calt {\n' + path.read_text()
                                 + '\n} calt;'), glyphNames=[g.name for g in font.glyphs]).parse()
        font.features['calt'].code = '\n'.join(parsed.statements[-1].asFea().splitlines()[1:-1]).lstrip()
        sync._extend_inter_contextual_case(font)
        self.assertEqual(original, font.features['calt'].code)
        self.assertEqual(prefixes, [(p.name, p.code) for p in font.featurePrefixes])


if __name__ == '__main__':
    unittest.main()
