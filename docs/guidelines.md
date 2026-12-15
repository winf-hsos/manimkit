# Leitlinien für Erklärvideos

Gesammelt aus den ersten beiden Versuchen auf hands-on-computer-science.de (Dezember 2026), dem Binärfilm in Englisch und Deutsch und einem stummen Clip zur Abtastung. Tempo, Pausen und Musik sind Erfahrungswerte, die je Szene nach Gehör abgestimmt werden, keine festen Vorgaben.

## Wann sich ein Video lohnt

Vor der Produktion den Satz „Studierende sollen verfolgen können, wie …“ vervollständigen. Nennt die Antwort nur zwei Endzustände, zuerst ein Standbild versuchen.

| Lernziel | Format | Beispiel |
|---|---|---|
| einen Aufbau nachschlagen oder zwei Zustände vergleichen | Standbild oder SVG | Stellenwerte eines Bytes |
| im eigenen Tempo von Schritt zu Schritt gehen | stagekit auf der Folie oder als Abbildung in der Lektion | einen Befehl durch den Prozessor verfolgen |
| mehrere Größen gleichzeitig in Bewegung verfolgen | Video mit manimkit | ein Messfenster verschieben und den Mittelwert mitzeichnen |
| eigene Eingaben und Vermutungen ausprobieren | interaktiver Demonstrator | die Abweichung zweier Uhren ändern |

Ploetzner, Berney und Bétrancourt (2021, [doi:10.1111/jcal.12476](https://doi.org/10.1111/jcal.12476)) fanden einen Vorteil für Animationen vor allem dann, wenn die Veränderung selbst gelernt werden muss. Ob ein Clip den Studierenden hilft, prüft eine neue Aufgabe.

## Ein anderer Weg als die Folien

Ein Video ist keine bewegte Kopie der Folien (Nicolas, 14.12.2026). Von den Folien übernimmt es nur die Geschichte, also die Reihenfolge der Gedanken; erklärt wird sie auf einem anderen Weg, stark visuell und getragen von Übergängen und Animationen. So bekommen die Studierenden, die der Folienvortrag nicht erreicht hat, einen zweiten Zugang.

- Vor der Szene eine Bildidee suchen, die den Gedanken von selbst einsichtig macht, etwa Bits als Punkte in einer Spalte, aus denen zwei ein Paar bilden, das eine Spalte nach links wandert. Tabellen, Schaltpläne und Aufbauten der Folien nicht nachzeichnen.
- Jeder neue Begriff wächst durch eine Verwandlung aus dem Bild davor; das Bild wechselt selten hart, und erklärender Text im Bild bleibt knapp.
- Kurz bleiben: 60 bis 100 Sekunden sind das Ziel, zwei Minuten die obere Grenze.

## Inhalt

- Eine Lernfrage je Clip. Beispiel und Fachbegriffe kommen aus der Lektion, zu der das Video gehört.
- Gleiche Größen behalten ihre Position und Farbe über alle Szenen.
- Die Darstellung aus einem geprüften Rechenmodell ableiten und Zahlenbeispiele mit ihren Sonderfällen von Hand gegenprüfen.
- Eine Frage am Schluss nennt, was gesucht ist, bei Umrechnungen also das Zielsystem („What is the decimal value of this binary number?“). Bildschirmtext, gesprochene Frage, Untertitel und hervorgehobene Antwort drücken dieselbe Richtung aus.
- Die Lösung erscheint erst nach einer echten Denkpause; rund vier Sekunden sind ein Ausgangswert (`pauses` in `clip.toml`), in der Veranstaltung hält man dort an.

## Bild

- Das Design folgt der `style.toml` der Folien, zu denen der Clip gehört; die Rollen der Farben haben dieselbe Bedeutung wie auf den Folien. Im CS-Pilot: dunkler Grund, heller Text, Hinweise blau, das aktive Element gelb.
- **Kopfzeile**: links oben genau die Adresse der Seite (`brand`), ohne Logo davor, rechts das Thema (`topic`), darunter eine feine Linie. Sie bleibt das ganze Video über stehen.
- **Szenenüberschriften** haben höchstens eine Zeile, auch in der Übersetzung, und keine zweite darunter. Erklären die Beschriftungen die Szene schon, entfällt die Überschrift: beim Vergleich der Stellenwerte genügen „binary“ und „decimal“ an ihrer Zahlenreihe.
- Alle Texte im Bild sind englisch und klein geschrieben, wie auf den englischen Folien, in jeder Sprachfassung.
- **Linien liegen immer hinter den Objekten, die sie verbinden** (Nicolas, 15.12.2026): Leitungen, Stummel und Verbinder laufen hinter Punkten, Gattern, Lampen und Kästen, auch wenn sie später entstehen oder ein Punkt über sie wandert. `wire()` aus `manimkit.shapes` liegt deshalb auf Ebene −1; eigene Verbindungslinien bekommen `set_z_index(-1)`.
- Den unteren Rand für die Untertitel frei halten (unterhalb von y = −3 in Szeneneinheiten).
- Den Clip auch in der Breite der Textspalte und auf dem Handy beurteilen, besonders Zahlen, Formeln und Zeilenlängen.
- Anfang, Übergänge, Zwischenzustände und Ende als Einzelbilder ansehen: überlagerte Zahlen, abgeschnittene Texte, Pfeile, Lesbarkeit mit Untertiteln.

## Ton

- Nicolas bevorzugt ein ruhiges Tempo: Die Aufnahme wird bei gleicher Tonhöhe auf 86 % verlangsamt (`speed`).
- Die Stimme ist Nicolas' ElevenLabs-Stimme „Nicolas Stimme“ mit `eleven_multilingual_v2`. Erst aufnehmen, wenn Bild und Text abgestimmt sind; für die Abstimmung genügt die stumme Vorschau.
- Rauschen wird vor dem Schnitt gemindert, geschnitten wird an der leisesten Stelle zwischen zwei Sätzen, die Ränder werden weich ausgeblendet, und ein sehr leiser gleichmäßiger Raumton bleibt darunter, damit keine digitale Stille die Schnitte verrät. Wörter und Atem an jeder Naht anhören.
- Leise Klaviermusik ist optional (`[music] piano`): ein eigens synthetisiertes Stück mit 60 Schlägen je Minute, 12,5 dB unter der Stimme. Sie darf leise Konsonanten nicht überdecken.
- Der fertige Film liegt bei etwa −16 LUFS.
- **Abkürzungen, die man als Wort spricht, bekommen ihre Sprechform** (Nicolas, 15.12.2026): Die Stimme buchstabiert großgeschriebene Wörter wie AND sonst. Im Skript steht dann `AND{and}`: Die Untertitel zeigen AND, die Stimme sagt „and“. Satzzeichen stehen hinter der Klammer (`AND{and},`). Nach der Aufnahme an der Dauer des Worts in `words.json` prüfen, ob es gesprochen und nicht buchstabiert wurde.
- **Ziffern als Wörter so stellen, dass sie betont werden** (Nicolas, 15.12.2026): „a dot for every one“ klingt wie „everyone“, weil die Stimme „every one“ zusammenzieht und „one“ tief und kurz spricht. Besser ist ein Satzbau, der nur die Ziffer zulässt („a dot stands for a one“), und dazu Anführungszeichen in der Sprechform (`one{"one"}`), die das Wort etwa doppelt so lang und höher sprechen lassen. Prüfen lässt sich das an der Dauer des Worts (unbetont etwa 0,22 s, betont 0,45 s).
- Betonung und Satzzeichen: Ohne Satzzeichen endet ein Wort am Satzende oft abrupt. Im Bild und in den Untertiteln steht das Satzzeichen, das gemeint ist, auch wenn der Sprechtext für die Aufnahme ein anderes braucht.

## Untertitel

- Fest ins Bild gerendert, Arial fett in Größe 44 bei 1080p, 48 Pixel über dem unteren Rand. Die Wortgruppe bleibt stehen, nur das gesprochene Wort wechselt von Hellgrau zu Gelb.
- Lange Sätze werden nach Breite geteilt, bevorzugt nach einem Komma nahe der Mitte.
- Die SRT liegt daneben zur Weiterverwendung; der Player auf der Seite bekommt keine eigene Spur, sonst stünden die Untertitel doppelt im Bild.
- Bei einer stummen Lesefrage bleibt die Frage im Bild stehen, ohne wandernde Hervorhebung.

## Prüfen vor dem Vorlegen

- Keine Meldung `late by …` beim Rendern.
- Einzelbilder an jedem Szenenwechsel, an der Frage und am Schluss angesehen.
- Untertitel und Ton stimmen Wort für Wort überein, auch nach Pausen.
- Der Film hat höchstens 10 MB (Grenze der Plattform; `[output] max_mb`).
- Den fertigen Film einmal am Stück gesehen und gehört.
