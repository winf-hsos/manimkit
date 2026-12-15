---
name: manimkit
description: Kurze Erklärvideos mit Manim bauen, im Design der stagekit-Folien (Farben und Schriften aus der style.toml), mit Nicolas' Stimme über ElevenLabs, eingebrannten Untertiteln mit Wortmarkierung und weiteren Sprachfassungen, in denen nur Stimme und Untertitel wechseln. Für neue Erklärvideos, Änderungen an bestehenden und Übersetzungen.
---

# manimkit: Erklärvideos mit Manim

Ein Erklärvideo zeigt eine Veränderung, die man verfolgen muss, um sie zu verstehen: Punkte, die sich zu Stellen bündeln, ein Messfenster, das wandert. Es dauert ein bis zwei Minuten, hat eine Lernfrage und endet oft mit einer Frage zum Selbstrechnen. `<manimkit>` steht für den Ordner dieses Repositorys.

| Datei | wann lesen |
|---|---|
| `docs/guidelines.md` | **vor jedem neuen Video ganz**: wann ein Video lohnt, Bild, Ton, Untertitel, Prüfung |
| `template/` | Aufbau eines Clip-Ordners; `scene.py` ist ein kleines vollständiges Beispiel |
| `manimkit/scene.py` | die Hilfen einer Szene (`at`, `txt`, `num`, `heading`, `rim`, `wipe`, `end`) |
| `manimkit/shapes.py` | Gatter (AND, OR, XOR), Leitungen, Lampen und Kästen wie auf den Folien |
| `docs/hocs.md` | wenn das Video auf hands-on-computer-science.de kommt |

## Die Grundsätze

- **Das Design kommt aus stagekit.** Ein Clip nennt in `clip.toml` die `style.toml` der Folien, zu denen er gehört, und `manimkit` liest sie mit den Regeln von stagekit (Vorgaben, Vorlagen). Farben werden nie in eine Szene geschrieben, sondern über ihre Rolle verwendet: `self.style.yellow` für das, worum es gerade geht, `blue` für Verweise und die Leitfarbe, `gray_light` für Zweitwichtiges. Was eine Farbe bedeutet, steht in den Gestaltungsregeln von stagekit und gilt hier genauso. Videos sind immer dunkel.
- **Alle Texte im Bild sind englisch, in jeder Sprachfassung** (Nicolas, 14.12.2026). Eine Übersetzung ändert nur Stimme und Untertitel. Die Szene kennt deshalb keine Übersetzungen.
- **Die Bewegung folgt dem Wort, nicht der Uhr.** Ein `|` vor einem Wort im Sprechtext ist eine Marke; `self.at(i, mark=k)` wartet, bis das k-te markierte Wort von Satz i gesprochen wird. Die Übersetzung setzt ihre Marken an die passenden Wörter, so bleibt jede Sprache im Takt, ohne dass die Szene angefasst wird.
- **Sprechform in geschweiften Klammern:** `AND{and}` zeigt im Untertitel AND, die Stimme sagt „and“ statt A-N-D. Marke und Sprechform lassen sich verbinden (`|AND{and}`).
- **Die Referenzsprache gibt den Takt vor** (in der Regel Englisch). Eine andere Sprache übernimmt nach jedem Satz die Pause der Referenz und bekommt nie weniger Zeit als sie.
- **Privat bleibt privat.** Ein Clip-Ordner mit Szene, Sprechtexten, Aufnahmen und Zeitmarken liegt im privaten Arbeitsbereich des Projekts (bei HOCS unter OneDrive `Erklärvideos\<kennung>\`). Nur der fertige Film und sein Startbild verlassen ihn. An ElevenLabs geht nur der Sprechtext; der Schlüssel kommt aus `ELEVENLABS_API_KEY` und wird nie ausgegeben oder gespeichert.

## Der Ablauf

### 1. Lernfrage und Entwurf

Lektion, Folien und Quiz lesen, zu denen das Video gehört, und den Satz vervollständigen: „Studierende sollen verfolgen können, wie …“. Nennt die Antwort nur zwei Endzustände, genügt ein Standbild (siehe `docs/guidelines.md`). Dann den Clip anlegen:

```
python -m manimkit new <ordner> --style <pfad zur style.toml der Folien>
```

Im Ordner `script.en.txt` schreiben (ein gesprochener Satz je Zeile, Marken an den Wörtern, denen eine Bewegung folgt) und `scene.py` bauen. Eine Szene erbt von `ClipScene`, ruft `self.header()` auf, wartet mit `self.at(…)` auf Sätze und Marken und endet mit `self.end()`.

### 2. Stumme Vorschau

```
python -m manimkit render <ordner> --draft
```

Ohne Aufnahme schätzt `manimkit` die Wortzeiten aus der Textlänge, rendert in geringer Auflösung und brennt die Untertitel ein, ohne Ton. Die Vorschau zeigt Bewegung, Frage und Auflösung; Nicolas prüft daran fachliche Richtigkeit, Blickführung und Lesbarkeit. Einzelbilder mit `ffmpeg -ss <sekunde> -i <film> -frames:v 1 bild.png` ansehen, bevor du ihm die Vorschau vorlegst. Meldet die Szene `late by …`, kommt eine Bewegung zu spät: die Animation davor kürzen oder die Pause im Text verlängern.

### 3. Aufnahme mit Nicolas' Stimme

**Erst wenn Bild und Text abgestimmt sind.** Eine Aufnahme kostet Guthaben und trägt Nicolas' Stimme; deshalb vorher fragen, ob der Sprechtext freigegeben ist.

```
python -m manimkit voice <ordner> --lang en
python -m manimkit render <ordner> --lang en
```

Vorher in `clip.toml` unter `[voice]` Name und `voice_id` der Stimme eintragen; die Kennung steht nur im privaten Clip-Ordner, bei HOCS etwa in `take.de.settings.json` des Binärfilms. `voice` schreibt `take.en.mp3` mit den Zeiten jedes Zeichens und überschreibt eine vorhandene Aufnahme nur mit `--force`. `render` schneidet die Sätze an den leisesten Stellen, mindert Rauschen, verlangsamt auf `speed` (im Pilot 86 %), gleicht den Pegel an (`voice_rms`, −16 LUFS im fertigen Film), legt die Sätze auf die Zeitleiste, schreibt Untertitel und SRT, erzeugt das Klavier, rendert die Szene in 1080p, nimmt das Startbild ohne Untertitel und mischt alles zu `build/en/<kennung>.en.mp4`. Den fertigen Film am Stück ansehen und anhören.

### 4. Weitere Sprache

`script.de.txt` mit denselben Sätzen in derselben Reihenfolge und **derselben Zahl an Marken je Satz** schreiben; `manimkit` bricht sonst ab. Nach Nicolas' Freigabe des Textes:

```
python -m manimkit voice <ordner> --lang de
python -m manimkit render <ordner> --lang de
```

Ist ein Komma zu kurz für das, was das Bild in der Zeit zeigt, bekommt der Satz in `[timing.de] comma_pauses` eine Pause nach jedem Komma.

### 5. Korrekturen

| Änderung | was neu entsteht |
|---|---|
| Zeichnung, Farbe, Beschriftung im Bild | nur `render`, die Aufnahmen bleiben |
| Farbe oder Schrift für alle Videos | die `style.toml` (stagekit), dann `render` |
| Tempo, Pausen, Musik | `clip.toml`, dann `render` |
| ein gesprochener Satz | Text ändern, nach Freigabe neu aufnehmen; `voice` nimmt heute die ganze Sprache auf |

### 6. Veröffentlichen

```
python -m manimkit publish <ordner> --to <media-ordner> [--lang en de]
```

kopiert `<kennung>.<sprache>.mp4` und `.jpg` dorthin und verweigert Entwürfe ohne Stimme. Was danach auf der Plattform zu tun ist, steht für HOCS in `docs/hocs.md`. Veröffentlichen, pushen oder hochladen nur auf Nicolas' ausdrückliches Wort.

## Einrichtung

Python 3.14 mit `pip install -r <manimkit>/requirements.txt` (Manim Community 0.22.1), FFmpeg mit libass im Pfad, stagekit unter `$STAGEKIT`, `~/.claude/skills/stagekit` oder `C:\code\stagekit`. Einmal `pip install -e <manimkit>` in der Umgebung, dann geht `python -m manimkit` aus jedem Ordner. Ist die Codeschrift der `style.toml` (Roboto Mono) nicht installiert, nimmt `manimkit` Consolas und sagt es; für Videos, die genau wie die Folien aussehen sollen, Roboto Mono installieren.

Tests: `python -m unittest discover -s tests`.

## Pflege

Diesen Skill pflegt vorerst der HOCS-Agent (`02 - Lehrinhalte\Hands-on Computer Science`), der ihn auch hauptsächlich verwendet (Nicolas, 14.12.2026); später übernimmt ihn ein eigener Agent. Änderungswünsche gehen an ihn. Die `style.toml` gehört stagekit: Ein neues Feld, das nur Videos brauchen, gehört in `clip.toml`, nicht dorthin.
