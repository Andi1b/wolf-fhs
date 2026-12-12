# WOLF Modbus – gemeinsame Home-Assistant-Integration

## Ziel

Eine einzige Home-Assistant-Integration mit dem Domain-Namen `wolf_modbus`. Sie verwaltet beide WOLF-Geräte am selben Waveshare RS485-to-Ethernet-Gateway:

- WOLF CWL-2-400: Modbus-Slave-ID 20
- WOLF FHS-280: Modbus-Slave-ID 21

In Home Assistant werden die Geräte als getrennte Geräte-/Config-Entry-Instanzen unter derselben Integration angelegt. Es gibt keine getrennten CWL- und FHS-Integrationen mehr im Zielzustand.

## Gateway und Transport

Gateway-Standardwerte (im Setup änderbar):

- Host: `192.168.1.48`
- TCP-Port: `502`
- Waveshare-Modus: TCP Server, Modbus TCP-to-RTU
- RS485: 19200 Baud, 8 Datenbits, Even parity, 1 Stopbit (8E1)

Es wird genau ein gemeinsamer Modbus-TCP-Client pro Gateway-Endpunkt verwendet. Alle Lese- und Schreiboperationen beider Slave-IDs laufen durch dieselbe `asyncio.Lock`-basierte Warteschlange. Der Gateway-Client wird erst geschlossen, wenn kein Geräteeintrag ihn mehr verwendet.

## Gerätearchitektur

- Eine Integration: `wolf_modbus`.
- Pro physischem Gerät ein eigener Geräteeintrag mit Geräteart und Slave-ID.
- CWL und FHS teilen denselben Gateway-Manager, Client und Operations-Lock.
- Jede Geräteinstanz behält ihren eigenen Registerkatalog, Coordinator, Pollingplan und Entity-Satz.
- Entladen eines Geräteeintrags beendet nur dessen gerätespezifische Laufzeit und gibt seine Gateway-Lease frei.
- Die letzte Lease schließt die TCP-Verbindung.

## CWL-Funktionsumfang

Die CWL-Seite soll die bestehende Integration `wolf_cwl2` und den Client `wolf-325==0.1.2` als Grundlage verwenden. Zu erhalten sind:

- vollständige dokumentierte CWL-Datenpunkte und virtuelle Werte
- gestaffeltes Polling und bestätigter Gerätezustand
- validierte Schreibzugriffe mit Read-back-Verifikation
- Monitor-only-, temporärer und persistenter Steuerungsmodus
- Profile, gewünschter Zustand und Wiederabgleich nach Verbindungsabbruch
- Diagnose-, Reparatur- und Wiederherstellungsfunktionen
- geschützte Reset-Aktionen

Der CWL-Client erzeugt standardmäßig selbst einen Modbus-Client. Die Integration muss deshalb einen Transportadapter bereitstellen, der den gemeinsamen Gateway-Client und den gemeinsamen Lock nutzt. Ein unveränderter zweiter CWL-Client ist ausdrücklich nicht zulässig.

## FHS-Funktionsumfang

Die FHS-Seite übernimmt die bestehende Registerdefinition aus `wolf_fhs`:

- dokumentierte Input Register via FC04
- dokumentierte Holding Register via FC03
- bisherige Sensoren, Binärsensoren und Zahlen-Entitäten
- Skalierung: Register 7, 8 und 19 durch 10; Register 15 durch 100; Firmware 119 durch 10

Die bisherigen Ausschlüsse bleiben bestehen. Holding Register 26, 29 und 114–117 werden weder als normale Schreib-Entitäten angeboten noch über die Integrationslogik beschrieben.

Die bisherige FHS-Geräteeinstellung `Only RD` wird von der Integration nicht verändert. Schreibzugriffe bleiben von der geräteseitigen Freigabe abhängig.

## Gemeinsame Sicherheitsregeln

- Jede Modbus-Anfrage beider Geräte wird serialisiert.
- Keine unvalidierten Raw-Register-Schreibdienste.
- FHS-Schreibwerte werden gegen die dokumentierten Grenzen geprüft.
- CWL-Schreibwerte verwenden die validierten Setter des `wolf-325`-Clients.
- Read-back-Verifikation ist Voraussetzung für die Veröffentlichung eines bestätigten neuen Zustands.
- Persistente Sollwertwiederherstellung ist nur nach expliziter Aktivierung erlaubt.
- Ein Geräte-Reset bleibt gesondert abgesichert.

## Migration

Die alten Integrationen bleiben bis zum erfolgreichen Funktionstest installiert und unverändert. Die neue Integration wird unter dem Domain-Namen `wolf_modbus` parallel entwickelt und getestet.

Vor dem Entfernen der alten Integrationen sind zu prüfen:

1. CWL- und FHS-Geräteidentifikation.
2. Vollständigkeit und Plausibilität der Sensorwerte.
3. Polling und Verfügbarkeit bei beiden Slave-IDs.
4. Schreibschutz und Rückleseprüfung.
5. Profile und persistente Sollwerte der CWL.
6. Entladen eines Geräts, während das andere weiterläuft.
7. Entity-ID-Änderungen und betroffene Automationen/Dashboards.

Die alte FHS-Integration und die bisherige CWL-Integration werden erst nach bestandener Migration entfernt. Ein Home-Assistant-Neustart ist erforderlich, um den neuen Python-Code zu laden.

## Entwicklungsstand

- [x] Ziel-Domain `wolf_modbus` angelegt.
- [x] Manifest mit den benötigten Laufzeitbibliotheken angelegt.
- [x] Gemeinsamen Gateway-Manager mit einer TCP-Verbindung und gemeinsamer Sperre begonnen.
- [ ] CWL-Client auf den gemeinsamen Transportadapter umstellen.
- [ ] FHS-Coordinator und Entitäten auf den Gateway-Manager umstellen.
- [ ] Gemeinsamen Config-Flow und Geräteauswahl implementieren.
- [ ] CWL-Funktionsumfang in die neue Domain portieren.
- [ ] Tests für paralleles Polling, Unload/Reload, Fehler und Schreibzugriffe.
- [ ] HACS-/hassfest-Validierung und Installationstest.
