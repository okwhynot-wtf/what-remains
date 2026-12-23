# Double bass · Pizzicato

Each file starts at the beginning of its piece. Keep the opening silence when importing the MIDI. The files include a tempo map at 960 ticks per quarter note in 3/4. Use a plucked double bass sound at concert pitch.

| Piece | First entry | Performance | Written part | Note data |
| --- | --- | --- | --- | --- |
| 01 | Bar 8 | [MIDI](01.mid) | [PDF](../../pdf/parts/01/pizz.pdf) · [MusicXML](../../musicxml/parts/01/pizz.musicxml) | [JSON](01.json) |
| 03 | Bar 18 | [MIDI](03.mid) | [PDF](../../pdf/parts/03/pizz.pdf) · [MusicXML](../../musicxml/parts/03/pizz.musicxml) | [JSON](03.json) |
| 05 | Bar 9 | [MIDI](05.mid) | [PDF](../../pdf/parts/05/pizz.pdf) · [MusicXML](../../musicxml/parts/05/pizz.musicxml) | [JSON](05.json) |
| 08 | Bar 12 | [MIDI](08.mid) | [PDF](../../pdf/parts/08/pizz.pdf) · [MusicXML](../../musicxml/parts/08/pizz.musicxml) | [JSON](08.json) |

## Reading the note data

Each JSON file lists the plucks in performance order. The score position and the recorded timing are given separately so the small pushes and delays around the beat are available to a performer.

| Field | Meaning |
| --- | --- |
| `beat` | Quarter notes from the start of the piece, beginning at zero |
| `n` | MIDI note number at sounding pitch |
| `at` | Performed onset in seconds from the beginning of the piece |
| `d` | Performed duration in seconds |
| `velocity` | MIDI attack velocity |
| `level` | Relative gain in dB used when rendering the note |

The written double bass sounds one octave below the page. The notation groups the gestures into readable values, while the MIDI keeps individual attacks and releases.
