import machine
import utime

# ALS-PT19 is an analog light sensor — connect its output to an ADC-capable pin.
# GP26 = ADC0, GP27 = ADC1, GP28 = ADC2 are the ADC pins on the Pico.
SENSOR_PIN = 26

adc = machine.ADC(SENSOR_PIN)

# The Pico ADC returns a 16-bit value (0–65535) referenced to 3.3V.
ADC_MAX = 65535
VREF = 3.3

SAMPLE_INTERVAL_MS = 100  # Sample every 100 ms

while True:
    raw = adc.read_u16()
    voltage = (raw / ADC_MAX) * VREF
    print(f"raw={raw}  voltage={voltage:.4f}V")
    utime.sleep_ms(SAMPLE_INTERVAL_MS)