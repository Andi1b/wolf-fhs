# WOLF Brauchwasser Wärmepumpe

Eigenständige Home-Assistant-Integration für die WOLF FHS-280 M3 über Modbus TCP.

## Eigenschaften
- Eigene Domain `wolf_brauchwasser_wp`, unabhängig von der bisherigen `wolf_fhs`-Integration und der WOLF-CWL-Integration.
- Standard-Gateway `192.168.1.48:502`, Slave-ID `21`.
- Sensoren für dokumentierte Input- und Holding-Register.
- Binärsensoren für Betriebszustände und Störmeldung.
- Number-Entitäten für freigegebene numerische Sollwerte und Parameter.
- Schreibzugriffe mit Register-Whitelist, Wertebereichsprüfung und Rücklesekontrolle.
- Einstellbares Abfrageintervall.

## Installation über HACS
1. HACS → Integrationen → Drei-Punkte-Menü → Benutzerdefinierte Repositories.
2. `https://github.com/Andi1b/wolf-fhs` als Integration hinzufügen.
3. **WOLF Brauchwasser Wärmepumpe** herunterladen.
4. Home Assistant neu starten.
5. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach „WOLF Brauchwasser Wärmepumpe“ suchen.

## Verbindung
- Gateway-IP: `192.168.1.48` (änderbar)
- TCP-Port: `502`
- Modbus-Slave-ID: `21`
- Standard-Abfrageintervall: 30 Sekunden
- RS485: 19200 Baud, 8 Datenbits, Even Parity, 1 Stopbit (8E1)

## Schreibschutz und Sicherheit
Die Register 26, 29 und 114–117 werden nicht als Schreib-Entitäten angeboten. Die Einstellung **Only RD** an der FHS wird nicht verändert. Ist das Gerät auf Only RD eingestellt, weist es Schreibzugriffe selbst zurück. Schreibzugriffe werden nur für explizit freigegebene Register angeboten und nach dem Schreiben durch Rücklesen geprüft.

## Entwicklungsstand
Der Code ist als eigenständige Integration angelegt. Vor dem produktiven Einsatz sind Python-/Home-Assistant-Validierung sowie ein Test mit der konkreten FHS-280 und dem Waveshare-Gateway erforderlich. Die bisherige `wolf_fhs`-Integration erst entfernen, wenn die neue Integration erfolgreich eingerichtet und geprüft wurde.
