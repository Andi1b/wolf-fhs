# WOLF Brauchwasser Wärmepumpe

Eigenständige Home-Assistant-Integration für die WOLF FHS-280 M3 über Modbus TCP zu RTU/RS485.

## Eigenschaften
- Eigene Domain `wolf_brauchwasser_wp`, unabhängig von der bestehenden `wolf_fhs`-Integration und der WOLF-CWL-Integration.
- Sensoren für alle in der WOLF-Tabelle dokumentierten Input- und Holding-Register.
- Binärsensoren nur für Register, die WOLF ausdrücklich als OnOff definiert.
- Status-Register 16 und Unit_Alarm-Register 18 bleiben Rohwerte. WOLF veröffentlicht in der Anleitung keine Bit-Decodierung; deshalb werden daraus keine erfundenen Einzelzustände oder pauschalen Alarm-Binärwerte abgeleitet.
- Number-Entitäten für freigegebene numerische Sollwerte und Parameter. Bei Only RD sind sämtliche Number-Steuerelemente nicht verfügbar.
- Schreibzugriffe sind per Whitelist begrenzt, prüfen den Wertebereich, lesen Register 117 unmittelbar vor dem Schreiben und lesen den neuen Wert zur Verifikation zurück.
- Blockweises Lesen zusammenhängender Registerbereiche und einstellbares Abfrageintervall.
- Mindestversion Home Assistant: 2025.1.0.

## Installation über HACS
1. HACS öffnen und **Integrationen** auswählen.
2. Oben rechts das Drei-Punkte-Menü öffnen und **Benutzerdefinierte Repositories** wählen.
3. Repository-URL `https://github.com/Andi1b/wolf-fhs` eintragen.
4. Kategorie **Integration** auswählen und hinzufügen.
5. In HACS nach **WOLF Brauchwasser Wärmepumpe** suchen und installieren.
6. Home Assistant neu starten.
7. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **WOLF Brauchwasser Wärmepumpe** suchen.

Die Integration liegt im Standardbranch `main`. Eine Hardwareprüfung mit der konkreten FHS-280 M3 und dem Waveshare-Gateway steht noch aus. Die vorhandene Einstellung **Only RD** wird nicht verändert; Schreibzugriffe werden bei fehlender Freigabe lokal blockiert.

## Verbindung
- Gateway-IP: `192.168.1.48` (änderbar)
- TCP-Port: `502`
- Modbus-Slave-ID: `21`
- Standard-Abfrageintervall: 30 Sekunden
- Gateway: Modbus TCP-to-RTU
- RS485: 19200 Baud, 8 Datenbits, Even Parity, 1 Stopbit (8E1)

## Registerabgleich
Primärquelle ist die WOLF-Betriebsanleitung `9149553_202405`, Ausgabe 05/2024, für FHS-280-S-230V-e2-M3 und FHS-280-HE-230V-e2-M3, Abschnitt 9.4 (Seiten 49–50).

- Input Register FC04: 0, 1, 7–19 und 119.
- Holding Register FC03: 4–23, 25–33, 103–109 und 114–117.
- Temperaturen T1/T2/T3 und Firmware-Version haben eine Dezimalstelle.
- T1/T2/T3 werden als signed int16 dekodiert. Die WOLF-Tabelle nennt das Vorzeichenformat nicht ausdrücklich; eine unabhängige FHS280-Implementierung verwendet ebenfalls signed int16 für diese Temperaturregister. Die konkrete Geräteanzeige muss bei der Inbetriebnahme gegengeprüft werden.
- DA0 wird mit 1000 = 10,00 V und 500 = 5,00 V skaliert und nur bei erkanntem EC-Lüfter als verfügbar dargestellt.
- Sprache 11 (Kroatisch) ist in der Optionsliste aufgeführt, obwohl die Min/Max-Spalte derselben WOLF-Tabelle 0–10 ausweist. Die Integration bildet die explizite Optionsliste ab und lässt Wert 11 zu.
- Register 16 (Status) und 18 (Unit_Alarm) sind Bitfelder. WOLF sagt, dass externe Geräte zur Interpretation der Datenbits benötigt werden; ohne die Bitdefinitionen zeigt die Integration nur den Rohwert.

## Werte-Codierung der Auswahlregister
Die Werte sind entsprechend der WOLF-Bedien- und Modbus-Tabelle zu verstehen:

- Register 7 Timer: `0=Aus`, `1=Ein`.
- Register 12 Betriebsart: `0=Aus`, `1=nur Wärmepumpe`, `2=nur Elektroheizung`, `3=Wärmepumpe + Elektroheizung`, `4=Kessel`, `5=Wärmepumpe + Kessel`.
- Register 13 Legionellenschutz: `0=Aus`, `1=60 °C`, `2=65 °C`.
- Register 15 WP-Lüfter bei AC: `0=niedrig`, `1=hoch`.
- Register 16 KWL-Bereitschaft bei AC: `0=Aus`, `1=niedrig`, `2=hoch`.
- Register 17 PV-Modus: `0=Aus`, `1=nur Wärmepumpe`, `2=nur Elektroheizung`, `3=Wärmepumpe + Elektroheizung`.
- Register 20 Ferienfunktion: `0=Aus`, `1=1 Woche`, `2=2 Wochen`, `3=3 Wochen`, `4=3 Tage`, `5=manuell`.
- Register 22 Boost: `0=Aus`, `1=Ein`.
- Register 23 Lüfterpause: `0=Aus`, `1=30 min/15 s`, `2=30 min/30 s`, `3=60 min/15 s`, `4=60 min/30 s`, `5=90 min/15 s`, `6=90 min/30 s`.
- Register 25 Sprache: `0=Englisch`, `1=Deutsch`, `2=Französisch`, `3=Niederländisch`, `4=Spanisch`, `5=Italienisch`, `6=Dänisch`, `7=Schwedisch`, `8=Norwegisch`, `9=Polnisch`, `10=Slowenisch`, `11=Kroatisch`.
- Register 27 Signalanode: `0=Aus`, `1=Ein`.

Die Home-Assistant-Steuerelemente für diese Parameter sind derzeit numerische Eingabefelder. Die Wertelisten sind hier dokumentiert; eine spätere UI-Verbesserung kann die Auswahlparameter als Select-Entitäten darstellen.

## Schreibschutz und Modellgrenzen
- Register 26 (Defrost) ist laut WOLF ausdrücklich nicht zu verändern.
- Register 29 (Fan_type) wird nur gelesen. WOLF kennzeichnet die AC-Auswahl als „Bitte nicht verändern“ und den EC-Modus für diese Baureihe als „nicht zu verwenden“.
- Register 30–32 (EC-Lüfterstufen) sind nur lesbar und werden nicht als Steuerelemente angeboten.
- Die Lüftersteuerung 15 (WP_LS) und 16 (KWL) ist auf die dokumentierten AC-Werte begrenzt: WP_LS 0–1, KWL 0–2. Bei einem anderen oder nicht eindeutig gelesenen Lüftertyp werden diese Steuerelemente nicht verfügbar.
- Register 114–117 (Modbus-Adresse, Baudrate, Parität, ModbusAllowWrite) werden nur gelesen. Die Integration ändert keine Kommunikationsparameter.
- Register 117 wird unmittelbar vor einem Schreibversuch gelesen. Nur der Wert 1 bedeutet laut WOLF „Allow write“. Bei 0, fehlendem Wert oder Lesefehler wird ein Schreibversuch lokal unterbunden.
- Die FHS-Einstellung **Only RD** wird von der Integration nicht geändert. Es wird kein Schreibtest gegen das Gerät vorgenommen.
- Weitere Modbus-Parameter können laut WOLF sichtbar sein, dürfen aber nicht verändert werden, da sonst ein Garantieausschluss drohen kann.

## Dokumentationsabweichungen und offene Hardwareprüfung
- Die WOLF-Tabelle gibt für Sprache 0–10 als Min/Max an, führt in der Werteliste aber zusätzlich 11 = Croatian auf.
- Für KWL/FanCon nennt die Min/Max-Spalte 0–2, während die Werteliste auch 3 = EC High enthält. Die Betriebsanleitung beschreibt für den AC-Lüfter die Werte Off/Low/High und warnt vor der Verwendung des EC-Modus. Die Integration setzt deshalb bei AC die Grenze 0–2 und stellt keine EC-Steuerung bereit.
- Die WOLF-Tabelle spezifiziert die Vorzeichenkodierung von T1/T2/T3 nicht. Die signed-int16-Auswertung stützt sich ergänzend auf eine unabhängige FHS280-Codebasis; der Messwert ist am konkreten Gerät zu verifizieren.
- Ein Hardwaretest kann wegen der Geräteeinstellung **Only RD** nur lesend erfolgen. Schreibfunktionen werden nicht durch Testschreibvorgänge geprüft.

## Entwicklungsstand
Die Registerdefinitionen wurden mit der genannten WOLF-Betriebsanleitung sowie einer unabhängigen FHS280-Implementierung abgeglichen. Python-Compile-/JSON-Test, hassfest und HACS-Validierung liefen erfolgreich. Ein echter Betrieb unter Home Assistant und ein lesender Test mit dem konkreten Gerät und Waveshare-Gateway stehen noch aus.

Die bisherige `wolf_fhs`-Integration erst entfernen, wenn die neue Integration erfolgreich eingerichtet und geprüft wurde.
