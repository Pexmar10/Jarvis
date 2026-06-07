# 🎬 Web-Steuerung - Los geht's!

## 🚀 Jetzt funktioniert alles vom Browser!

Du brauchst **NICHT mehr Telegram**. Alles läuft jetzt über die Website!

---

## 📍 3 URLs die du brauchst:

### 1️⃣ **HAUPTSTEUERUNG** (zum Klicken)
```
http://localhost:8000/static/projector-control.html
```
👉 Hier stellt du den Projektor ein, wählst Farben, zeichnest Formen

### 2️⃣ **PROJECTOR DISPLAY** (zum Anschauen)
```
http://localhost:8000/projector-screen
```
👉 Zeige das auf deinem Beamer/Projector an (oder zweiter Monitor)

### 3️⃣ **oder direkt von der Hauptseite**
```
http://localhost:8000/
```
👉 Klick auf den **🎬 Projektor** Button in der Sidebar

---

## 🎮 Schnelle Beispiele

### Beispiel 1: Roten Kreis anzeigen
```
1. Öffne: http://localhost:8000/static/projector-control.html
2. Klick auf rote Farbe (rot)
3. Klick: ⭕ Kreis Button
4. Schaue auf Beamer - Roter Kreis erscheint!
5. Ziehe ihn auf dem Beamer-Bildschirm herum
```

### Beispiel 2: Lehrer-Nachricht
```
1. Gehe zum "Text" Tab
2. Schreib: "Guten Morgen Klasse!"
3. Klick: 📨 Nachricht Senden
4. Text erscheint auf dem rechten Bildschirm des Beamers
```

### Beispiel 3: Vollständige Lektion
```
1. ✓ Einschalten Button → Projektor an
2. 🎓 Lehrer Button → Teacher Mode
3. Wähle Grün, Kreis → Form zeichnen
4. Ziehe sie herum (auf Beamer-Bildschirm)
5. "Text" Tab → "Aufgabe 1: Markiert den Punkt"
6. 🗑️ Alles Löschen → Fertig!
```

---

## 🖱️ Drag & Drop (Verschieben)

### So verschiebst du Formen:

1. **Öffne beide Browser-Fenster:**
   - Links: http://localhost:8000/static/projector-control.html
   - Rechts: http://localhost:8000/projector-screen

2. **Zeichne eine Form (Links)**
   - Farbe wählen → Kreis Button klicken

3. **Verschiebe sie (Rechts)**
   - Klick auf die Form
   - Ziehe mit Maus
   - Form folgt dir! ✨

---

## 🎨 Farben (wählbar)

Klicke einfach auf die Farbe, dann auf die Form:

| Farbe | Beispiel | Code |
|-------|----------|------|
| 🔴 Rot | ●●● | #FF0000 |
| 🟢 Grün | ●●● | #00FF00 |
| 🔵 Blau | ●●● | #0000FF |
| 🟡 Gelb | ●●● | #FFFF00 |
| 🟣 Magenta | ●●● | #FF00FF |
| 🔷 Cyan | ●●● | #00FFFF |
| 🟠 Orange | ●●● | #FFA500 |
| ⚪ Weiß | ●●● | #FFFFFF |
| ⚫ Schwarz | ●●● | #000000 |
| 🟣 Violett | ●●● | #800080 |

---

## 🎯 Formen

```
⭕ KREIS
   - Schön für Markierungen
   - Gut für Lernpunkte

▭ RECHTECK
   - Für Bereiche
   - Gut für Strukturen

△ DREIECK
   - Für Pfeile
   - Gut für Hervorhebung
```

---

## 📊 Status-Panel (Rechts)

Das zeigt dir:

```
Power:      ✓ An / ✗ Aus
Modus:      teacher / screen_mirror / off
Helligkeit: Aktuelle %
Kontrast:   Aktuelle %
Objekte:    Anzahl der Formen
Nachrichten: Anzahl der Lehrer-Nachrichten
```

---

## ☀️ Helligkeits-Slider

Oben rechts kannst du die Helligkeit und den Kontrast anpassen:

```
☀️ Helligkeit: 0% (dunkel) → 100% (hell)
⚡ Kontrast:   0% (niedrig) → 100% (hoch)
```

Perfekt für verschiedene Lichtverhältnisse im Klassenzimmer!

---

## 📱 Lehrer-Bildschirm

### Wo es angezeigt wird:
- **Rechts auf der Projector-Screen** (25% der Breite)
- Grüner Rahmen = aktiv
- Zeigt alle Nachrichten chronologisch

### Nachrichtentypen:
- **💬 Text** (Blau) - Normale Nachrichten
- **✓ Status** (Grün) - System-Meldungen  
- **⚡ Befehl** (Gelb) - Aktionen
- **✗ Fehler** (Rot) - Probleme

---

## 🔧 Häufige Aktionen

| Du möchtest... | Klick auf... |
|---|---|
| Projektor anschalten | ✓ Einschalten |
| Projektor ausschalten | ✗ Ausschalten |
| Zu Lehrer-Modus wechseln | 🎓 Lehrer |
| Deinen Bildschirm spiegeln | 🖥️ Spiegeln |
| Alles löschen | 🗑️ Alles Löschen |
| Vollbildschirm am Beamer | 📺 Vollbildschirm |
| Status aktualisieren | 🔄 Aktualisieren |

---

## 📋 Befehl-Eingabe

Im **Objekte Tab** kannst du auch Befehle eingeben:

```
"projektor an"              → Einschalten
"projektor aus"             → Ausschalten
"lehrer"                    → Lehrer-Modus
"spiegeln"                  → Mirror-Modus
"löschen"                   → Alles löschen
"status"                    → Status zeigen
```

---

## 🎓 Unterrichts-Beispiel

```
Start:
  - Öffne Kontrolloberfläche
  - Öffne Beamer-Bildschirm (nebeneinander)
  
1. Projector einschalten
   → Klick: ✓ Einschalten
   
2. Lehrer-Modus aktivieren
   → Klick: 🎓 Lehrer

3. Gitter anzeigen (für Koordinaten)
   → Farbe: Grün
   → Größe: 15
   → Befehl: "gitter" (oder manuell 5x5 Rechtecke)

4. Punkte markieren
   → Farbe: Rot
   → Form: Kreis (für jeden Punkt)
   → Drag & Drop anordnen

5. Begrüßung
   → Text-Tab
   → "Willkommen zur Geometrie-Lektion!"
   → Senden

6. Aufgabe stellen
   → "Markiert den Punkt A bei (3,5)"
   → Senden

7. Feedback geben
   → "Sehr gut, Klasse! 👏"
   → Senden
```

---

## 💡 Tipps & Tricks

### Mehrere Formen
```
1. Farbe 1 + Form 1 + Klick → Form 1 ✅
2. Farbe 2 + Form 2 + Klick → Form 2 ✅  
3. Farbe 3 + Form 3 + Klick → Form 3 ✅
→ Alle 3 sind jetzt sichtbar!
```

### Präzises Verschieben
```
1. Kleines Fenster: Kontrolloberfläche
2. Großes Fenster: Beamer-Ansicht
3. Form langsam ziehen für exakte Positionen
```

### Mit Sound arbeiten
```
- Lehrer-Nachrichten auf Beamer zeigen
- Du sprichst dazu
- Visuell + Auditiv = Besser Merken!
```

---

## ❌ Wenn etwas nicht funktioniert

| Problem | Lösung |
|---------|--------|
| Kontrollseite lädt nicht | Browser neu laden (F5) |
| Formen erscheinen nicht | "Einschalten" klicken |
| Drag funktioniert nicht | Auf `/projector-screen` Seite probieren |
| Projektor reagiert nicht | Status-Feld prüfen |
| Nachricht nicht sichtbar | Beamer-Seite prüfen (rechte Seite) |

---

## 🌐 Windows/macOS/Linux

Funktioniert auf **ALLEN Systemen**! 
- Nur ein Browser nötig
- Chrome, Firefox, Edge - alle OK
- Auf jedem Monitor/Beamer anzeigbar

---

## 🎬 Loslegen!

### Schritt 1: Öffne diese URL
```
http://localhost:8000/static/projector-control.html
```

### Schritt 2: Klick "Einschalten"
```
✓ Einschalten
```

### Schritt 3: Zeichne etwas
```
Farbe wählen → Form klicken
```

### Schritt 4: Schaue auf den Beamer
```
Fertig! 🎉
```

---

## 📚 Mehr Infos

- **Vollständige Doku**: `WEB_PROJECTOR_CONTROL.md`
- **API Referenz**: `backend/PROJECTOR_README.md`
- **Architektur**: `PROJECTOR_ARCHITECTURE.md`

---

**Los geht's! Der Beamer wartet! 🚀✨**

Viel Spaß mit deinem neuen Projector-System!
