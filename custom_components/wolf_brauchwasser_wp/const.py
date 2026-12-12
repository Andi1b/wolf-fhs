"""Constants and register catalogue for the WOLF FHS-280 M3."""
DOMAIN = "wolf_brauchwasser_wp"
CONF_SLAVE = "slave"
CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_PORT = 502
DEFAULT_SLAVE = 21
DEFAULT_HOST = "192.168.1.48"
DEFAULT_SCAN_INTERVAL = 30
MIN_SCAN_INTERVAL = 10
PLATFORMS = ["sensor", "binary_sensor", "number"]

INPUT_REGISTERS = {
    0: ("DI1_Pressostat", "Druckschalter"),
    1: ("DI2_Solcelle", "PV-Eingang"),
    7: ("T1", "Temperatur T1 Verdampfer"),
    8: ("T2", "Temperatur T2 Speicher"),
    9: ("compressor", "Verdichter"),
    10: ("electric_heater", "Elektroheizung"),
    11: ("boiler", "Kesselrelais"),
    12: ("solenoid", "Magnetventil"),
    13: ("capacitor", "Kondensatorrelais"),
    14: ("fan", "Ventilator"),
    15: ("da0", "Analogausgang DA0"),
    16: ("status", "Status-Bitfeld"),
    17: ("rest_days", "Verbleibende Tage"),
    18: ("alarm", "Alarm-Bitfeld"),
    19: ("T3", "Temperatur T3"),
    119: ("firmware", "Firmware-Version"),
}

# FC03 Holding Register. Registers 26, 29 and 114-117 are deliberately omitted.
HOLDING_REGISTERS = {
    4: ("t_setpoint", "Warmwasser-Solltemperatur", 5, 62, "°C", True),
    5: ("t_min", "Mindesttemperatur T1", 5, 62, "°C", True),
    6: ("t2_min", "Mindesttemperatur T2", 5, 62, "°C", True),
    7: ("timer", "Timer", 0, 1, None, True),
    8: ("start_hour", "Timer Startstunde", 0, 23, None, True),
    9: ("start_minute", "Timer Startminute", 0, 59, None, True),
    10: ("stop_hour", "Timer Stoppstunde", 0, 23, None, True),
    11: ("stop_minute", "Timer Stoppminute", 0, 59, None, True),
    12: ("h_pump", "Betriebsart Heizquelle", 0, 5, None, True),
    13: ("legionella_auto", "Legionellenschutz", 0, 2, None, True),
    14: ("wwprotec", "Mindesttemperatur Rücklauf", 5, 20, "°C", True),
    15: ("fan_oper", "WP-Lüfterbetrieb", 0, 3, None, True),
    16: ("fan_con", "KWL-Lüfterstufe", 0, 3, None, True),
    17: ("solacel", "PV-Betriebsart", 0, 3, None, True),
    18: ("sc_hp", "PV-Solltemperatur Wärmepumpe", 5, 62, "°C", True),
    19: ("sc_el", "PV-Solltemperatur Elektroheizung", 5, 62, "°C", True),
    20: ("holiday", "Ferienfunktion", 0, 5, None, True),
    21: ("man_days_set", "Manuelle Abwesenheitstage", 1, 99, "Tage", True),
    22: ("boost", "Boost", 0, 1, None, True),
    23: ("fan_pause", "Lüfterpause", 0, 6, None, True),
    25: ("language", "Sprache", 0, 10, None, True),
    27: ("anode", "Anodenfunktion", 0, 1, None, True),
    28: ("t_max", "Maximale Warmwassertemperatur", 5, 62, "°C", True),
    30: ("ec_fan_level1", "EC-Lüfterstufe 1", 0, 100, "%", True),
    31: ("ec_fan_level2", "EC-Lüfterstufe 2", 0, 100, "%", True),
    32: ("ec_fan_level3", "EC-Lüfterstufe 3", 0, 100, "%", True),
    33: ("legionella_days", "Legionellenintervall", 3, 14, "Tage", True),
    103: ("rtc_second", "Uhrzeit Sekunde", 0, 59, None, False),
    104: ("rtc_minute", "Uhrzeit Minute", 0, 59, None, False),
    105: ("rtc_hour", "Uhrzeit Stunde", 0, 23, None, False),
    106: ("rtc_weekday", "Uhrzeit Wochentag", 0, 7, None, False),
    107: ("rtc_date", "Uhrzeit Tag", 1, 31, None, False),
    108: ("rtc_month", "Uhrzeit Monat", 1, 12, None, False),
    109: ("rtc_year", "Uhrzeit Jahr", 0, 99, None, False),
}
WRITABLE_REGISTERS = {
    address: definition
    for address, definition in HOLDING_REGISTERS.items()
    if definition[5] and address not in {26, 29, 114, 115, 116, 117}
}
BINARY_SENSORS = {
    0: ("Druckschalter", None),
    1: ("PV-Eingang", None),
    9: ("Verdichter", "running"),
    10: ("Elektroheizung", "heat"),
    11: ("Kesselrelais", None),
    12: ("Magnetventil", None),
    13: ("Kondensatorrelais", None),
    14: ("Ventilator", None),
}
