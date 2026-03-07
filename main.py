import machine
import utime
import collections

# ALS-PT19 is an analog light sensor — connect its output to an ADC-capable pin.
# GP26 = ADC0, GP27 = ADC1, GP28 = ADC2 are the ADC pins on the Pico.
SENSOR_PIN = 26

adc = machine.ADC(SENSOR_PIN)

# The Pico ADC returns a 16-bit value (0–65535) referenced to 3.3V.
ADC_MAX = 65535
VREF = 3.3

SAMPLE_INTERVAL_MS = 100  # Sample every 100 ms
TRIGGER_THRESHOLD = 1000

last_trigger_us = None  # Time of last rising edge
was_low = False
sample_count = 0

while True:
    raw = adc.read_u16()
    voltage = (raw / ADC_MAX) * VREF

    sample_count += 1
    if sample_count % 10 == 0:
        print(f"raw={raw}  voltage={voltage:.4f}V")

    now_low = raw < TRIGGER_THRESHOLD
    if now_low != was_low:
        print('Change!', was_low, now_low)
        now_us = utime.ticks_us()
        if now_low:
            # Light blocked
            if last_trigger_us:
                elapsed_us = utime.ticks_diff(now_us, last_trigger_us) / 1000
                print(f"raw={raw}  voltage={voltage:.4f}V  elapsed={elapsed_us}us since last trigger")
            last_trigger_us = now_us
    was_low = now_low

    if sample_count % 10 == 0:
        print(f"raw={raw}  voltage={voltage:.4f}V")

    utime.sleep_ms(SAMPLE_INTERVAL_MS)