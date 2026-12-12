# WOLF Modbus – Home Assistant

Eine gemeinsame Home-Assistant-Integration für WOLF-Geräte über einen Modbus-TCP-zu-RS485-Gateway.

## Unterstützte Geräte

| Gerät | Standard-Slave-ID | Funktionen |
|---|---:|---|
| WOLF CWL-2-400 | 20 | Messwerte und dokumentierte Einstellungen über den Controller `wolf-325` |
| WOLF FHS-280 | 21 | Dokumentierte Input- und Holding-Register, Status-Binärsensoren und Zahlen-Entitäten |

Beide Geräte können dieselbe Gateway-IP und denselben TCP-Port verwenden. Die Integration verwaltet dafür einen gemeinsamen TCP-Client und serialisiert alle Modbus-Anfragen über eine gemeinsame Sperre.

## Gateway-Einstellungen

- Gateway-IP: `192.168.1.48` (änderbar)
- TCP-Port: `502`
- RS485: 19200 Baud, 8 Datenbits, Even Parity, 1 Stopbit (8E1)
- CWL-2-400: Slave-ID 20
- FHS-280: Slave-ID 21
- Standard-Abfrageintervall: 30 Sekunden

## FHS-280 Sicherheit und Register

Die dokumentierten M3 Input-Register (FC04) und Holding-Register (FC03) werden einzeln gelesen, damit keine undokumentierten Registerlücken überbrückt werden.

Holding Register 26 (Defrost), 29 (Fan type) und 114–117 (Modbus-Kommunikation / Schreibfreigabe) werden nicht als Schreib-Entitäten angeboten.

**Wichtig:** Ist die FHS im Gerätemenü auf **Only RD** eingestellt, weist das Gerät Schreibzugriffe zurück. Die Integration verändert diese Geräteeinstellung nicht. Schreib-Entitäten bleiben sichtbar; ein Schreibversuch wird als Fehler gemeldet.

## Installation über HACS

1. HACS → Integrationen → Drei-Punkte-Menü → Benutzerdefinierte Repositories.
2. `https://github.com/Andi1b/wolf-fhs` als Integration hinzufügen.
3. **WOLF Modbus** installieren.
4. Home Assistant neu starten.
5. Einstellungen → Geräte & Dienste → Integration hinzufügen → **WOLF Modbus**.
6. Gerätetyp auswählen und Gateway-IP, Port und Slave-ID bestätigen.

## Migration von den bisherigen Integrationen

Die bisherigen Integrationsordner bleiben im Repository erhalten, damit eine laufende Installation nicht vorzeitig beschädigt wird. Nach erfolgreicher Prüfung der neuen Integration können die alten Geräte-Einträge in Home Assistant entfernt und als WOLF Modbus neu eingerichtet werden. Dabei können sich Entity-IDs ändern; Automationen und Dashboards müssen gegebenenfalls angepasst werden.

## Entwicklungsstatus

Die gemeinsame Grundintegration, Geräteauswahl, gemeinsame Gateway-Verbindung sowie die ersten FHS- und CWL-Plattformen sind im Entwicklungszweig enthalten. Vor einer produktiven Migration müssen Installation und Gerätekommunikation mit beiden realen Geräten geprüft werden. Die CWL-Profil- und erweiterten Service-Funktionen des ursprünglichen Integrationspakets sind noch nicht vollständig in diese gemeinsame Integration übernommen.

## Abhängigkeiten und Lizenz

Die CWL-Steuerlogik verwendet `wolf-325==0.1.2` als Paketabhängigkeit. Dieses Paket steht unter MIT-Lizenz; der Original-Lizenztext ist im Upstream-Projekt verfügbar: https://github.com/JulianKimmig/wolf-325/blob/main/LICENSE
