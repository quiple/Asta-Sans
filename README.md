![Astr](https://raw.githubusercontent.com/quiple/astr/main/documentation/header.svg)

# Astr

Astr is a Korean–Latin sans serif for interfaces that mix Hangul, Latin text,
numbers, and symbols. It combines [Asta Sans](https://github.com/42dot/Asta-Sans)
and [Inter](https://github.com/rsms/inter), matching their stroke thickness so
the two scripts carry a similar visual weight at the same CSS font weight.

[Interactive specimen](https://quiple.dev/font/astr) ·
[Download fonts](https://github.com/quiple/astr/releases/latest)

## Use Astr on the web

The variable font uses the family name `Astr` and supports weights 200–600 and
optical sizes 14–32.

### npm

```sh
npm install @quiple/aster
```

Import the stylesheet in your app entry point or root layout.

```js
import "@quiple/aster/astr.css";
```

### CDN

For a plain HTML page, add this stylesheet to the document head.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@quiple/aster@1.0.15/fonts/webfonts/astr.css">
```

After loading either stylesheet, set the font family in your global CSS.

```css
body {
  font-family: "Astr", system-ui, sans-serif;
}
```

For static WOFF2 files, import `@quiple/aster/static.css`. It defines
`Astr` for text and `Astr Display` for larger sizes.

## Design

Asta Sans provides the base font. Astr remaps the weight coordinates and
matches the strokes of Hangul ㅇ against Inter’s `O`, `o`, and `0` at text and
display optical sizes. It then combines glyphs from both fonts at the matched
weights and optical sizes.

Where both projects contain the same glyph or OpenType functionality, Astr
uses Inter's outlines, kerning, classes, and feature definitions. Glyphs and
OpenType features that exist only in Asta Sans are retained.

### Weight comparison

Hangul, numerals, and Latin letters can look uneven in weight within a line
even when they share the same CSS `font-weight`. Pretendard provides a familiar
reference for Korean interfaces and also draws on Inter for its Latin glyphs.
At each weight below, compare the balance between “춘천행” and “8:45 AM” within
each typeface.

Both [Astr 1.015](https://github.com/quiple/astr/releases/tag/v1.015) and
[Pretendard 1.3.9](https://github.com/orioncactus/pretendard/releases/tag/v1.3.9)
are shown at 38 px and CSS weights 400, 500, and 600. Astr is set to optical
size 24.

![“춘천행 · 8:45 AM” set in Astr and Pretendard at weights 400, 500, and 600.](documentation/weight-comparison.png)

If you prefer the look of Source Han Sans for Hangul, we recommend Interlude.
It pairs Inter’s Latin glyphs with Pretendard’s Source Han Sans–derived Hangul
and adjusts their relative weight for mixed-script text.
[Interlude project](https://github.com/avanturation/interlude)

## License

Astr is distributed under the [SIL Open Font License 1.1](OFL.txt).
