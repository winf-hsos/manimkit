# Videos auf hands-on-computer-science.de

Stand 14.12.2026; die verbindliche Regel steht im Repository der Plattform (`hands-on-web-app`) in `docs/knowledge-schema.md` beim Typ `video`.

- **Ablage**: Der Clip-Ordner liegt privat unter OneDrive `02 - Lehrinhalte\Hands-on Computer Science\Erklärvideos\<kennung>\`. In das Repository kommen nur die freigegebenen Filme und Startbilder.
- **Design**: `style` in `clip.toml` zeigt auf die `style.toml` der Folien desselben Bereichs, für Informatik etwa `knowledge/content/code-systems-slides/slides/style.toml`.
- **Ein Video ist ein eigener Inhalt** (Nicolas, 14.12.2026), damit es eine eigene Seite, einen Code, einen Sucheintrag und einen Link hat: `knowledge/content/<kennung>/` mit `en.md` (Leitfassung, `type: video`, `file: media/<kennung>.mp4`, Code aus `node scripts/new-code.mjs`) und `de.md` (`translation_of: en`). Die Seite spielt je Sprache `media/<kennung>.<sprache>.mp4`, daneben das Startbild `.jpg`.
- `python -m manimkit publish <clip-ordner> --to <hands-on-web-app>/knowledge/content/<kennung>/media` legt beides dorthin.
- **Der Text des Inhalts ist die Textalternative**: Er beschreibt, was im Film geschieht, auch Frage und Auflösung, und sagt in der deutschen Fassung, dass die Beschriftungen im Bild englisch sind.
- **In der Lektion** steht das Video als eigene Zeile `![Video: <titel>](item:<kennung>)`; der Player erscheint dort mit einer Zeile darüber, die auf die Seite des Videos verweist. Als Material einer Lektion hat das Video keine eigenen Lernziele.
- `npm test` und `npm run build` prüfen MP4 je Sprache, Startbild und die Grenze von 10 MB. Gepusht wird nur auf Nicolas' ausdrückliches Wort.
