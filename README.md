# Languages

Other languages for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the music player firmware for the Shanling Q2.

Q2 Pod is in English. With this card app installed, System settings shows **Language** again: pick one and the Q2 restarts in it. The language picked is copied to the Q2 itself, so it stays when the card is out or swapped. Removing the app in the App Store sets the Q2 back to English from its next start. A text the language has no line for is shown in English.

It needs Q2 Pod 1.9.1 or later. Install it from Q2 Pod's App Store (Library → App Store), or unzip `langs.zip` at the card's root (it holds one folder, `.langs`). It has no row of its own: it only adds the Language row.

It also carries an Arabic font, so Arabic, Persian and Urdu titles, artists, albums and lyrics show in any language, English too, right to left with their letters joined. Without it they are blank: no font on the Q2 has those letters.

The font also supplies pre-shaped Tamil and Devanagari syllables for the built-in Lyrics page on supporting firmware. Lyrics work with any interface language. The Devanagari map includes common Hindi conjuncts. Other conjuncts display with the halant visible.

## Languages

| Language | Table |
| --- | --- |
| Français | `lang/fr.tsv` |
| Deutsch | `lang/de.tsv` |
| Italiano | `lang/it.tsv` |
| 日本語 | `lang/ja.tsv` |
| 한국어 | `lang/ko.tsv` |
| Polski | `lang/pl.tsv` |
| Русский | `lang/ru.tsv` |
| 简体中文 | `lang/zh_CN.tsv` |
| Español | `lang/es.tsv` |
| ภาษาไทย | `lang/th.tsv` |
| 繁體中文 | `lang/zh_HK.tsv` |
| Українська | `lang/uk.tsv` |
| Čeština | `lang/cs.tsv` |
| Português (Brasil) | `lang/pt_BR.tsv` |
| Português (Portugal) | `lang/pt_PT.tsv` |
| Svenska | `lang/sv.tsv` |
| Română | `lang/ro.tsv` |
| Català | `lang/ca.tsv` |
| Беларуская | `lang/be.tsv` |
| Suomi | `lang/fi.tsv` |
| Dansk | `lang/da.tsv` |
| Nederlands | `lang/nl.tsv` |
| Türkçe | `lang/tr.tsv` |
| Magyar | `lang/hu.tsv` |
| Lietuvių | `lang/lt.tsv` |
| Slovenščina | `lang/sl.tsv` |
| Valencià | `lang/ca_valencia.tsv` |
| العربية | `lang/ar.tsv` |
| Slovenčina | `lang/sk.tsv` |
| Bosanski | `lang/bs.tsv` |
| Tiếng Việt | `lang/vi.tsv` |
| Norsk bokmål | `lang/nb.tsv` |
| Bahasa Indonesia | `lang/id.tsv` |
| Orangutan | `lang/ook.tsv` |

Arabic reads right to left with its letters joined, in the same layout as every other language: Q2 Pod's pages aren't mirrored. Not here yet:

- **Hebrew:** the pack's font has no Hebrew letters.
- **Kazakh:** the Q2's font lacks ә, ғ, қ, ң, ө, ұ, ү and һ.

Romanian is written with ş and ţ (cedilla), as the Q2's font has no ș and ț. Orangutan is every word as "Ook".

## A table

`lang/<code>.tsv` is UTF-8. Its first line is `# ` and the language's own name, which the Language page lists. Each other line is one text, three fields between tabs:

```
key	English	translation
```

The key and the English are what Q2 Pod asks for, copied from `en.tsv`; the translation is yours. Write a line break as `\n`, a tab as `\t` and a backslash as `\\`. A `%d`, `%s` or other conversion in the English stays in the translation, in the same order. A line whose English Q2 Pod no longer uses, or whose conversions differ from its English's, is skipped and that text shows in English, so an old table never breaks a newer Q2 Pod.

Two things the Q2 does with your text: a settings row whose English is `Title: value` (`Shortcut: %s`) is split at its `": "` into a label and a value, so keep that ASCII `": "` in those rows; and of a count's two lines (`%u song`, `%u songs`), the first shows for exactly 1 and the second for every other number, so in a language with more plural forms word the second to fit any of them (`Songs: %u`). One English text of Q2 Pod's own has one translation everywhere it shows.

`en.tsv` lists every text Q2 Pod shows, made from a build with Q2 Pod's `tools/langpack.py template BUILD`. Check a table against it, and against the Q2's font, before sending it:

```
python3 tools/langpack.py check en.tsv lang/de.tsv default.ttf
```

It names each line the Q2 would skip and each character the font lacks, then how many texts the table leaves in English.

## Building

`./build.sh` makes `dist/langs.zip`, the same bytes from build to build. It needs Python 3 with fontTools (`PYTHON=` names another Python), and the HarfBuzz `hb-shape` command. `tools/font.py` subsets Noto Sans Arabic UI and adds glyphs shaped at build time from Noto Sans Tamil and Noto Sans Devanagari. The combined `lang/font.ttf` uses the Q2's font metrics.

## Credits

The Simplified Chinese table started from gukey's, in Q2 Pod's pull request #452.

## License

GPL-3.0, as Q2 Pod. Noto Sans Arabic UI, [Noto Sans Tamil 2.004](https://github.com/notofonts/tamil/releases/tag/NotoSansTamil-v2.004) and [Noto Sans Devanagari 2.007](https://github.com/notofonts/devanagari/releases/tag/NotoSansDevanagari-v2.007) are under the SIL Open Font License 1.1. The zip carries all three license files.
