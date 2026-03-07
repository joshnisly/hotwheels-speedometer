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

SAMPLE_INTERVAL_MS = 10  # Sample every 100 ms
TRIGGER_THRESHOLD = 1000

samples = collections.deque((), 50)  # Rolling buffer of last 50 samples
last_trigger_us = None  # Time of last rising edge
above = False           # Whether previous sample was above threshold
sample_count = 0

while True:
    raw = adc.read_u16()
    voltage = (raw / ADC_MAX) * VREF
    now_us = utime.ticks_us()

    samples.append(raw)
    sample_count += 1

    if raw > TRIGGER_THRESHOLD:
        if not above:  # Rising edge
            if last_trigger_us is not None:
                elapsed_us = utime.ticks_diff(now_us, last_trigger_us)
                print(f"raw={raw}  voltage={voltage:.4f}V  elapsed={elapsed_us}us since last trigger")
            else:
                print(f"raw={raw}  voltage={voltage:.4f}V  (first trigger)")
            last_trigger_us = now_us
            sample_count = 0
        elif sample_count % 10 == 0:
            print(f"raw={raw}  voltage={voltage:.4f}V")
        above = True
    else:
        if sample_count % 10 == 0:
            print(f"raw={raw}  voltage={voltage:.4f}V")
        above = False

    utime.sleep_ms(SAMPLE_INTERVAL_MS)