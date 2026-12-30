# Languages

Other languages for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the music player firmware for the Shanling Q2.

Q2 Pod is in English. With this card app installed, System settings shows **Language** again: pick one and the Q2 restarts in it. The language picked is copied to the Q2 itself, so it stays when the card is out or swapped. Removing the app in the App Store sets the Q2 back to English from its next start. A text the language has no line for is shown in English.

It needs Q2 Pod 1.9.1 or later. Install it from Q2 Pod's App Store (Library → App Store), or unzip `langs.zip` at the card's root (it holds one folder, `.langs`). It has no row of its own: it only adds the Language row.

It also carries an Arabic font, so Arabic, Persian and Urdu titles, artists, albums and lyrics show in any language, English too, right to left with their letters joined. Without it they are blank: no font on the Q2 has those letters.

With Q2 Pod 1.9.7 or later, the font also shows Tamil and Hindi lyrics on Now Playing's lyrics page, in any language, their letters joined: it carries each syllable shaped beforehand as one glyph. For Devanagari that is every letter, each consonant with each vowel sign and nasal, and the conjuncts common in Hindi; a conjunct it doesn't list shows its halant. Titles, artists and albums in these scripts stay blank. The font is 0.8 MB, and is copied to the Q2 too.

With Q2 Pod 2.0.0 or later, it also carries every Chinese, Japanese and Korean character (`lang/cjk.ttf`, 8.9 MB, copied to the Q2 too). Q2 Pod's own font keeps the common ones; the pack's shows the rarer ones in titles, artists, albums, lyrics and the pinyin keyboard, in any language. Without it they are blank.

### Using a custom CJK font

On Q2 Pod firmware that lists `cjkcustom` in `/tmp/q2-addon.caps`, font tools can use `/mnt/data/q2-cjk-custom.ttf`. The player tries that font first. Updates to Languages and removal of the app leave it in place. Remove the custom font and restart to use the pack’s font again.

If your tool still writes `/mnt/data/q2-cjk.ttf`, move `.q2/apps/langs/lang/cjk.ttf` off the card, then apply your custom font again and restart. Before Q2 Pod moves Languages, the file is at `.langs/lang/cjk.ttf`. Keep the other files for translations and the other scripts. Repeat after a Languages update, which puts `cjk.ttf` back on the card.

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

Arabic reads right to left with its letters joined, in the same layout as every other language: Q2 Pod's pages aren't mirrored. Not here yet:

- **Hebrew:** the pack's font has no Hebrew letters.
- **Kazakh:** the Q2's font lacks ә, ғ, қ, ң, ө, ұ, ү and һ.

Romanian is written with ş and ţ (cedilla), as the Q2's font has no ș and ț.

## A table

`lang/<code>.tsv` is UTF-8. Its first line is `# ` and the language's own name, which the Language page lists. Each other line is one text, three fields between tabs:

```
key	English	translation
```

The key and the English are what Q2 Pod asks for, copied from `en.tsv`; the translation is yours. Write a line break as `\n`, a tab as `\t` and a backslash as `\\`. A `%d`, `%s` or other conversion in the English stays in the translation, in the same order. A line whose English Q2 Pod no longer uses, or whose conversions differ from its English's, is skipped and that text shows in English, so an old table never breaks a newer Q2 Pod.

Two things the Q2 does with your text: a settings row whose English is `Title: value` (`Shortcut: %s`) is split at its `": "` into a label and a value, so keep that ASCII `": "` in those rows; and of a count's two lines (`%u song`, `%u songs`), the first shows for exactly 1 and the second for every other number, so in a language with more plural forms word the second to fit any of them (`Songs: %u`). One English text of Q2 Pod's own has one translation everywhere it shows. The `Presets` row appears in both EQ and Playback → DSE. Use a short label that fits beside Studio or Spatial. Keep `Room` and `Listening Room` for older players.

The tables hold Q2 Pod's own texts only. A card app carries its translations in its own zip (Q2 Pod's [Card apps](https://github.com/DiamondBond/q2-pod/blob/main/docs/internals.md#card-apps), Languages).

`en.tsv` lists every text Q2 Pod shows, made from a build with Q2 Pod's `tools/langpack.py template BUILD`. Check a table against it, and against the Q2's font, before sending it:

```
python3 tools/langpack.py check en.tsv lang/de.tsv default.ttf
```

It names each line the Q2 would skip and each character the font lacks, then how many texts the table leaves in English.

## Building

`./build.sh` makes `dist/langs.zip`, the same bytes from build to build. It needs Python 3 with fontTools (`PYTHON=` names another Python) and HarfBuzz's `hb-shape`. `tools/font.py` makes `lang/font.ttf` from Noto Sans Arabic UI, cut to the characters Q2 Pod asks a pack's font for and sized to the Q2's own face, and `tools/indic.py` adds the Tamil and Devanagari syllables, shaped by `hb-shape` from Noto Sans Tamil and Noto Sans Devanagari.

## Credits

The Simplified Chinese table started from gukey's, in Q2 Pod's pull request #452.

## License

GPL-3.0, as Q2 Pod. Noto Sans Arabic UI, [Noto Sans Tamil 2.004](https://github.com/notofonts/tamil/releases/tag/NotoSansTamil-v2.004) and [Noto Sans Devanagari 2.007](https://github.com/notofonts/devanagari/releases/tag/NotoSansDevanagari-v2.007) are under the SIL Open Font License 1.1. The zip carries all three license files.
