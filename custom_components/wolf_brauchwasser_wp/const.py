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

# FC04 - Datapoint FS1076. Temperature values have one decimal place.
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
    16: ("status", "Status-Bitfeld (Rohwert)"),
    17: ("rest_days", "Verbleibende Abwesenheitstage"),
    18: ("alarm", "Unit_Alarm-Bitfeld (Rohwert)"),
    19: ("T3", "Temperatur T3"),
    119: ("firmware", "Firmware-Version"),
}

# FC03 - Read Holding Register. Tuple:
# (key, name, minimum, maximum, unit, writable)
# Registers 26, 29 and 114-117 are exposed read-only only.
HOLDING_REGISTERS = {
    4: ("t_setpoint", "Warmwasser-Solltemperatur", 5, 62, "°C", True),
    5: ("t_min", "Schwellwert sekundäre Wärmequelle (T min)", 5, 62, "°C", True),
    6: ("t2_min", "Mindesttemperatur im Abwesenheitsmodus (T2 min)", 5, 62, "°C", True),
    7: ("timer", "Timer", 0, 1, None, True),
    8: ("start_hour", "Timer Startstunde", 0, 23, None, True),
    9: ("start_minute", "Timer Startminute", 0, 59, None, True),
    10: ("stop_hour", "Timer Stoppstunde", 0, 23, None, True),
    11: ("stop_minute", "Timer Stoppminute", 0, 59, None, True),
    12: ("h_pump", "Betriebsart Wärmequelle", 0, 5, None, True),
    13: ("legionella_auto", "Legionellenschutz", 0, 2, None, True),
    14: ("wwprotec", "Mindesttemperatur Rücklauf (Tmin RL)", 5, 20, "°C", True),
    15: ("fan_oper", "WP-Lüfterbetrieb (modellabhängig)", 0, 3, None, True),
    16: ("fan_con", "Lüfterbetrieb Bereitschaft (modellabhängig)", 0, 3, None, True),
    17: ("solacel", "PV-Betriebsart", 0, 3, None, True),
    18: ("sc_hp", "PV-Solltemperatur Wärmepumpe", 5, 62, "°C", True),
    19: ("sc_el", "PV-Solltemperatur Elektroheizung", 5, 62, "°C", True),
    20: ("holiday", "Ferienfunktion", 0, 5, None, True),
    21: ("man_days_set", "Manuelle Abwesenheitstage", 1, 99, "Tage", True),
    22: ("boost", "Boost", 0, 1, None, True),
    23: ("fan_pause", "Lüfterpause", 0, 6, None, True),
    # The manual's Min/Max column says 0-10, but its enumeration includes 11 = Croatian.
    25: ("language", "Sprache", 0, 11, None, True),
    26: ("defrost", "Abtauart (nur Anzeige – nicht verändern)", 0, 2, None, False),
    27: ("anode", "Anodenfunktion", 0, 1, None, True),
    28: ("t_max", "Maximale Warmwassertemperatur", 5, 62, "°C", True),
    29: ("fan_type", "Lüftertyp (0 = AC, 1 = EC; nur Anzeige)", 0, 1, None, False),
    # These three setpoints apply to EC fans only; coordinator checks fan_type before writing.
    30: ("ec_fan_level1", "EC-Lüfterstufe 1 (nur Anzeige)", 0, 100, "%", False),
    31: ("ec_fan_level2", "EC-Lüfterstufe 2 (nur Anzeige)", 0, 100, "%", False),
    32: ("ec_fan_level3", "EC-Lüfterstufe 3 (nur Anzeige)", 0, 100, "%", False),
    33: ("legionella_days", "Legionellenintervall", 3, 14, "Tage", True),
    # The WOLF table does not publish min/max bounds for RTC values.
    103: ("rtc_second", "Uhrzeit Sekunde", None, None, None, False),
    104: ("rtc_minute", "Uhrzeit Minute", None, None, None, False),
    105: ("rtc_hour", "Uhrzeit Stunde", None, None, None, False),
    106: ("rtc_weekday", "Uhrzeit Wochentag", None, None, None, False),
    107: ("rtc_date", "Uhrzeit Tag", None, None, None, False),
    108: ("rtc_month", "Uhrzeit Monat", None, None, None, False),
    109: ("rtc_year", "Uhrzeit Jahr", None, None, None, False),
    # Modbus communication settings: readable diagnostics, never writable.
    114: ("modbus_address", "Modbus-Adresse (nur Anzeige)", 1, 247, None, False),
    115: ("modbus_baud", "Modbus-Baudrate (1 = 19200, 2 = 9600)", 1, 2, None, False),
    116: ("modbus_parity", "Modbus-Parität (0 = None, 1 = Odd, 2 = Even)", 0, 2, None, False),
    117: ("modbus_allow_write", "Modbus-Schreibfreigabe (1 = freigegeben)", 0, 1, None, False),
}

# Defensive deny-list remains even though protected entries are marked non-writable.
WRITABLE_REGISTERS = {
    address: definition
    for address, definition in HOLDING_REGISTERS.items()
    if definition[5] and address not in {26, 29, 114, 115, 116, 117}
}

# Input registers with an explicit OnOff data type in the WOLF table.
# Status 16 and Unit_Alarm 18 are bitfields, not simple booleans.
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
