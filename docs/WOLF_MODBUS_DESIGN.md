# WOLF Modbus – Integrationsentwurf

## Ziel

Eine Home-Assistant-Integration für zwei WOLF-Geräte an einem gemeinsamen Waveshare RS485-to-Ethernet-Gateway:

- WOLF CWL-2-400: Modbus-Slave-ID 20
- WOLF FHS-280: Modbus-Slave-ID 21

Die bisherige Integration `wolf_fhs` bleibt während Entwicklung und Migration unverändert erhalten. Die bestehende CWL-Integration wird nicht vorzeitig entfernt.

## Gemeinsame Verbindung

Gateway-Standardwerte (im Setup änderbar):

- Host: `192.168.1.48`
- TCP-Port: `502`
- Transport: Modbus TCP zum Waveshare-Gateway, danach RTU über RS485
- Serielle Schnittstelle: 19200 Baud, 8 Datenbits, Even parity, 1 Stopbit (8E1)

Es wird genau ein gemeinsamer Modbus-TCP-Client pro Gateway verwendet. Alle Lese- und Schreiboperationen beider Geräte laufen durch eine gemeinsame `asyncio.Lock`-basierte Operationswarteschlange. Die Multi-Host-Einstellung des Gateways ersetzt diese Serialisierung nicht.

## Geräte- und Eintragsmodell

- Gateway-Verbindung einmal konfigurieren.
- CWL und FHS als getrennte Geräte/Einträge hinzufügen.
- Jeder Geräteeintrag erhält seine eigene Slave-ID, Geräteidentität, Polling-Konfiguration und Entity-Zuordnung.
- Einträge verwenden denselben Gateway-Verbindungsmanager und dieselbe Operationssperre.
- Beim Entfernen eines Geräteeintrags wird nur dessen Laufzeit beendet; die Gateway-Verbindung bleibt bestehen, solange ein anderer Eintrag sie verwendet.

## CWL-Funktionsumfang

Die CWL-Seite soll auf der vorhandenen Integration `wolf_cwl2` und dem zugehörigen `wolf-325`-Client aufbauen. Vor einer Übernahme werden API, Lizenz, Abhängigkeiten und Home-Assistant-Kompatibilität geprüft.

Zu erhaltende Funktionsbereiche laut CWL-Projektbeschreibung:

- dokumentierte Sensoren und Einstellungs-Entitäten
- gestaffeltes Polling und bestätigter Gerätezustand
- validierte Schreibzugriffe mit Read-back-Verifikation
- Monitor-only-, temporärer und persistenter Steuerungsmodus
- Profile, gewünschter Zustand und Wiederabgleich nach Verbindungsabbruch
- Diagnose- und Wiederherstellungsfunktionen
- geschützte Reset-Aktionen

Diese Funktionen werden nicht als bereits portiert oder getestet betrachtet.

## FHS-Registermodell

Die FHS-Registerdefinitionen werden aus der bestehenden Integration übernommen:

- Input Registers: FC04, dokumentierte Adressen
- Holding Registers: FC03, dokumentierte Adressen
- Skalierung: Temperaturregister 7, 8 und 19 durch 10; DA0-Register 15 durch 100; Firmware-Register 119 durch 10

Die bisherigen Ausschlüsse bleiben bestehen. Die Holding Register 26, 29 und 114–117 werden weder als normale Schreib-Entitäten angeboten noch über die Integrationslogik beschrieben.

Die vorhandenen FHS-Schreib-Entitäten bleiben an die geräteseitige Freigabe gebunden. Bei Geräteeinstellung `Only RD` werden Schreibversuche vom Gerät abgewiesen; die Integration verändert diese Einstellung nicht.

## Sicherheit und Migration

1. Entwicklung ausschließlich auf dem Branch `wolf-modbus-development`.
2. Statische Prüfung, Tests mit simulierten Modbus-Antworten und Prüfung der Eintrags-/Entladepfade.
3. Installation als separate Integration und Test beider Slave-IDs.
4. Prüfung von Sensorwerten, Verfügbarkeit, Polling und – erst nach bewusster Freigabe – Schreibzugriffen.
5. Alte Integrationen erst nach erfolgreicher Verifikation deaktivieren/entfernen.

Entity-IDs können sich durch den neuen Integrations-Domain-Namen ändern. Vor der Migration müssen Automationen, Skripte und Dashboards auf betroffene Entity-IDs geprüft werden.

## Noch offene technische Prüfpunkte

- Wie die CWL-Bibliothek und die CWL-Integration sauber auf denselben Gateway-Client bzw. dieselbe Operationssperre umgestellt werden.
- Ob der CWL-Client externe Modbus-Client-/Transport-Injektion unterstützt oder einen Adapter benötigt.
- Ob HACS das gewünschte Mehrgeräte-/Mehrordner-Repository-Layout unterstützt oder ein separater HACS-Installationspfad nötig ist.
- Welche stabilen Geräteidentitäten für beide Modelle beim Setup zuverlässig ausgelesen werden können.

## Aktivierung

Änderungen an Python-Integrationen benötigen einen Home-Assistant-Neustart, damit der neue Code geladen wird. Die Entwicklung und Vorbereitung können vorher erfolgen; die vorhandenen Integrationen bleiben bis dahin aktiv.
