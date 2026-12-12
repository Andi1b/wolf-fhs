# WOLF Brauchwasser Wärmepumpe

Eigenständige Home-Assistant-Integration für die WOLF FHS-280 M3 über Modbus TCP zu RTU/RS485.

## Eigenschaften
- Eigene Domain `wolf_brauchwasser_wp`, unabhängig von der bisherigen `wolf_fhs`-Integration und der WOLF-CWL-Integration.
- Sensoren für die in der WOLF-Betriebsanleitung dokumentierten Input- und Holding-Register.
- Binärsensoren ausschließlich für die ausdrücklich als OnOff definierten Eingänge.
- Status-Register 16 und Unit_Alarm-Register 18 bleiben als Rohwerte sichtbar. Die WOLF-Anleitung veröffentlicht keine Bit-Decodierung; deshalb wird daraus kein vermeintlich eindeutiger Störmelder abgeleitet.
- Number-Entitäten für freigegebene numerische Sollwerte und Parameter.
- Lüfter-Steuerung bleibt auf die für die Baureihe dokumentierten AC-Werte begrenzt. Register 29 (Fan_type) sowie die EC-Lüfterstufen 30–32 sind ausschließlich lesbar.
- Schreibzugriffe verwenden eine Register-Whitelist, prüfen Wertebereiche, verlangen die direkt vor dem Schreiben gelesene Freigabe aus Register 117 und verifizieren den Wert durch Rücklesen. Bei Only RD sind sämtliche Number-Steuerelemente in Home Assistant nicht verfügbar.
- Abfrageintervalle sind einstellbar; zusammenhängende Registerbereiche werden blockweise gelesen.

## Installation über HACS
Die HACS-Installation wird erst nach Abschluss der Python-/Home-Assistant-Validierung und Veröffentlichung eines Releases freigegeben. Bis dahin bitte diese Entwicklungsfassung nicht installieren.

## Verbindung
- Gateway-IP: `192.168.1.48` (änderbar)
- TCP-Port: `502`
- Modbus-Slave-ID: `21`
- Standard-Abfrageintervall: 30 Sekunden
- Gateway: Modbus TCP-to-RTU
- RS485: 19200 Baud, 8 Datenbits, Even Parity, 1 Stopbit (8E1)

## Registerabgleich
Grundlage ist die WOLF-Betriebsanleitung `9149553_202405`, Ausgabe 05/2024, Abschnitt 9.4 (Modbus-Parameter, Seiten 49–50).

- Input Register FC04: 0, 1, 7–19 und 119.
- Holding Register FC03: 4–23, 25–33, 103–109 und 114–117.
- Temperaturen T1/T2/T3 und Firmware-Version haben eine Dezimalstelle.
- DA0 wird mit 1000 = 10,00 V und 500 = 5,00 V skaliert.
- Sprache 11 (Kroatisch) ist in der Optionsliste aufgeführt, obwohl die Min/Max-Spalte derselben Tabelle 0–10 ausweist. Die Integration bildet die explizite Optionsliste ab und lässt Wert 11 zu.
- Register 16 (Status) und 18 (Unit_Alarm) sind Bitfelder. Die Anleitung sagt, dass externe Geräte zur Interpretation der Datenbits benötigt werden; ohne die Bitdefinitionen werden die Rohwerte nicht als einzelne Zustände interpretiert.

## Schreibschutz und Sicherheit
- Die Register 26 (Defrost), 29 (Fan_type) und 114–117 (Modbus-Kommunikationsparameter einschließlich ModbusAllowWrite) werden nur gelesen und niemals als Number-Entitäten angeboten.
- WOLF kennzeichnet die Abtauart als „nicht verändern“ und warnt allgemein davor, weitere Modbus-Parameter zu ändern.
- Register 117 wird nur gelesen. Nur wenn es den dokumentierten Wert 1 (Allow write) meldet, werden Schreibvorgänge überhaupt versucht. Bei 0 oder fehlendem Wert werden sie lokal abgewiesen.
- Die FHS-Einstellung **Only RD** wird von der Integration nicht geändert. Es wird kein Schreibtest gegen das Gerät vorgenommen.
- WP-Lüfterbetrieb, Bereitschafts-Lüfterbetrieb und EC-Lüfterstufen sind modellabhängig. Schreibwerte werden anhand von Register 29 validiert; EC-Lüfterstufen sind nur für einen erkannten EC-Lüfter verfügbar.
- Die Register 30–32 (EC-Lüfterstufen) sind nur für EC-Lüfter vorgesehen. WOLF weist im Servicemenü darauf hin, dass der EC-Modus nicht verwendet werden soll; daher wird der erkannte Gerätetyp nicht durch die Integration geändert.

## Bekannte Dokumentationsabweichung / offene Hardwareprüfung
- Die WOLF-Tabelle gibt für Sprache 0–10 als Min/Max an, führt aber zusätzlich 11 = Croatian auf.
- Für FanCon nennt die Min/Max-Spalte 0–2, in der Werteliste wird jedoch auch 3 = EC High aufgeführt. Die Integration erlaubt Stufe 3 nur, wenn Register 29 tatsächlich EC meldet. Das muss am konkreten Modell noch plausibilisiert werden.
- Die WOLF-Anleitung beschreibt T1 als Verdampfertemperatur, nennt aber keine Datenkodierung für negative Temperaturen. Vor einer speziellen Vorzeichenbehandlung ist ein echter Messwertvergleich am Gerät erforderlich.

## Entwicklungsstand
Die Registerdefinitionen wurden mit der offiziellen WOLF-Anleitung für FHS-280-S-230V-e2-M3 und FHS-280-HE-230V-e2-M3 abgeglichen. Der Python-/Home-Assistant-Test sowie ein hardwareseitiger Funktionstest mit dem konkreten Gerät und Waveshare-Gateway stehen noch aus. Die bisherige `wolf_fhs`-Integration erst entfernen, wenn die neue Integration erfolgreich eingerichtet und geprüft wurde.
