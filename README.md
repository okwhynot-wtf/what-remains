<p align="center"><img src="artwork/cover.png" width="270" alt="What Remains · Ten Pieces After the Cantor Set"></p>

# What Remains

*Ten Pieces After the Cantor Set* · Reading edition 02 · 44:13

Divide a line into three equal lengths and take away the middle one. Repeat the gesture on each length that survives. In these ten pieces, the intervals that remain and the spaces between them shape the entrances of the players, the motion of a melody and the length of a silence.

[Download the complete edition](https://github.com/okwhynot-wtf/what-remains/archive/refs/heads/main.zip) · [Browse MusicXML](musicxml/) · [Rehearsal notes](docs/Reading.md)

Start with the **[study score](pdf/Study.pdf)**. Its introduction follows one line through seven divisions. Each chapter opens with a map of the players' entries, rehearsal suggestions and listening cues. The music follows in full.

| Book | Use | Print |
| --- | --- | --- |
| [Study score](pdf/Study.pdf) | Follow the recording, with notes and diagrams | A4 · 65 pages |
| [Conductor](pdf/Conductor.pdf) | All ten pieces at written pitch | A3 · 54 pages |
| [Piano](pdf/Piano.pdf) | Two hands, including the complete solo finale | A4 · 36 pages |
| [Players](pdf/Parts.pdf) | 58 individual parts, indexed by instrument | A4 · 103 pages |
| [Double bass](pdf/Double%20bass.pdf) | Four pizzicato and two bowed parts | A4 · 11 pages |

The contents pages are linked. For printing one part at a time, choose the numbered folders below. The [first reading notes](docs/Reading.md) give instrument ranges, pedal suggestions and passages to try together.

## The bass line

In 01, 03, 05 and 08 the plucked bass has its own part in the full score. It first enters in bars 8, 18, 9 and 12 respectively. The bass in 06 and 09 remains bowed. The other four pieces keep their original forces. Use the full scores to follow the ensemble recording. The separate piano book is a reduction for solo performance.

The [four MIDI performances](performance/bass/) include the tempo maps and expressive timing. Each accompanying JSON file gives the score position, timing, pitch and level of each pluck. The MIDI uses sounding pitch. The double bass part is written an octave higher.

## The ten pieces

| No. | Start | Bars | Score | Piano solo | Players |
| --- | --- | ---: | --- | --- | --- |
| 01 | 00:00 | 96 | [PDF](pdf/full/01.pdf) · [XML](musicxml/full/01.musicxml) | [PDF](pdf/piano/01.pdf) · [XML](musicxml/piano/01.musicxml) | [PDF](pdf/parts/01/) · [XML](musicxml/parts/01/) |
| 02 | 03:30 | 81 | [PDF](pdf/full/02.pdf) · [XML](musicxml/full/02.musicxml) | [PDF](pdf/piano/02.pdf) · [XML](musicxml/piano/02.musicxml) | [PDF](pdf/parts/02/) · [XML](musicxml/parts/02/) |
| 03 | 08:06.5 | 81 | [PDF](pdf/full/03.pdf) · [XML](musicxml/full/03.musicxml) | [PDF](pdf/piano/03.pdf) · [XML](musicxml/piano/03.musicxml) | [PDF](pdf/parts/03/) · [XML](musicxml/parts/03/) |
| 04 | 12:14 | 18 | [PDF](pdf/full/04.pdf) · [XML](musicxml/full/04.musicxml) | [PDF](pdf/piano/04.pdf) · [XML](musicxml/piano/04.musicxml) | [PDF](pdf/parts/04/) · [XML](musicxml/parts/04/) |
| 05 | 12:44 | 81 | [PDF](pdf/full/05.pdf) · [XML](musicxml/full/05.musicxml) | [PDF](pdf/piano/05.pdf) · [XML](musicxml/piano/05.musicxml) | [PDF](pdf/parts/05/) · [XML](musicxml/parts/05/) |
| 06 | 16:14 | 243 | [PDF](pdf/full/06.pdf) · [XML](musicxml/full/06.musicxml) | [PDF](pdf/piano/06.pdf) · [XML](musicxml/piano/06.musicxml) | [PDF](pdf/parts/06/) · [XML](musicxml/parts/06/) |
| 07 | 26:26.5 | 90 | [PDF](pdf/full/07.pdf) · [XML](musicxml/full/07.musicxml) | [PDF](pdf/piano/07.pdf) · [XML](musicxml/piano/07.musicxml) | [PDF](pdf/parts/07/) · [XML](musicxml/parts/07/) |
| 08 | 30:36.5 | 81 | [PDF](pdf/full/08.pdf) · [XML](musicxml/full/08.musicxml) | [PDF](pdf/piano/08.pdf) · [XML](musicxml/piano/08.musicxml) | [PDF](pdf/parts/08/) · [XML](musicxml/parts/08/) |
| 09 | 34:45.5 | 143 | [PDF](pdf/full/09.pdf) · [XML](musicxml/full/09.musicxml) | [PDF](pdf/piano/09.pdf) · [XML](musicxml/piano/09.musicxml) | [PDF](pdf/parts/09/) · [XML](musicxml/parts/09/) |
| 10 | 40:45.5 | 81 | [PDF](pdf/full/10.pdf) · [XML](musicxml/full/10.musicxml) | [PDF](pdf/piano/10.pdf) · [XML](musicxml/piano/10.musicxml) | [PDF](pdf/parts/10/) · [XML](musicxml/parts/10/) |

## Editing

Open a MusicXML file in your notation editor. Save your working copy separately before regenerating the edition. A rebuild replaces the generated MusicXML and PDFs. To make a change that survives a rebuild, edit the corresponding source file or the engraving rules in [score.py](scripts/score.py).

The [event files](source/) hold the original pitches, onset ticks, key velocities and release ticks at 960 ticks per quarter. The finale uses [the two-hand text score](source/finale.txt) plus the performance's seven grace notes. Each line with a vertical divider is one bar, upper hand then lower. Divide each hand evenly across the bar. A dot rests, a dash holds, a plus joins a chord and an asterisk gives weight.

The notation groups the humanised timing into readable values. It preserves all 8,272 source pitches across the full scores. It interprets releases, changes of hand, slurs, tempo directions and dynamics. A playback of these files will differ from the studio performances. The piano arrangements deliberately select and revoice lines. In 06 the complete 2,187-note pattern is recovered by counting middle digits in each ternary address. In 10 the full and piano editions use the same music.

## Rebuilding

Python 3.11 or newer is required. To write the 78 MusicXML files and check the notes, ties, transpositions and bar lengths, use the standard library.

```sh
python scripts/score.py
python scripts/check.py
```

For PDFs, use a virtual environment. Install the dependencies and a browser, then run the three print steps. The proof used Python 3.14 and Chrome. To use an existing Chrome installation, set `SCORE_BROWSER=chrome` in your environment and skip the Chromium download.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python scripts/engrave.py
python scripts/books.py
python scripts/bass_book.py
```

Verovio lays out the music. Chromium prints the vector pages. ReportLab draws the study maps, and PyMuPDF binds the books. Changes to the listening notes belong in [notes.py](scripts/notes.py). Layout widths in [engrave.py](scripts/engrave.py) were chosen for this edition. Check page turns after making changes. The build cache is local and can be recreated.

For an optional schema check, install lxml and run `python scripts/check.py path/to/musicxml.xsd` with a local MusicXML 4.0 schema and its imports resolved locally.

## About this edition

The pieces are numbered in performance order. Bowings, breath marks, harp pedals, difficult piano figures and page turns are open to revision in rehearsal. The repository contains the written music and supporting materials. The album audio, sample libraries and Live sets are separate.
