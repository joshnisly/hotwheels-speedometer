import machine
import utime
import collections

# ALS-PT19 is an analog light sensor — connect its output to an ADC-capable pin.
# GP26 = ADC0, GP27 = ADC1, GP28 = ADC2 are the ADC pins on the Pico.
FIRST_SENSOR_PIN = 26
SECOND_SENSOR_PIN = 27

MAX_TIME_RANGE = 1000 * 1000

SAMPLE_INTERVAL_MS = 10  # Sample every 100 ms
TRIGGER_THRESHOLD = 2000
SENSOR_DISTANCE_MM = 80


class Sensor:
    def __init__(self, pin):
        self.adc = machine.ADC(pin)
        self.last_blocked = None
        self.last_sample = None

    def sample(self):
        self.last_sample = self.adc.read_u16()
        now = utime.ticks_us()
        if self.last_sample < TRIGGER_THRESHOLD:
            if self.last_blocked is None:
                self.last_blocked = now

        if self.last_blocked is not None and now > self.last_blocked + MAX_TIME_RANGE:
            self.last_blocked = None

def calc_mph(elapsed_us):
    speed_m_s = (SENSOR_DISTANCE_MM / 1000.0) / (elapsed_us / 1_000_000.0)
    return speed_m_s * 2.23694


def main():
    sample_count = 0
    first = Sensor(FIRST_SENSOR_PIN)
    second = Sensor(SECOND_SENSOR_PIN)

    last_diff = None
    while True:
        sample_count += 1
        if sample_count % 100 == 0:
            print('Reading...', first.last_sample, second.last_sample)

        first.sample()
        second.sample()

        if first.last_blocked and second.last_blocked and \
                first.last_blocked < second.last_blocked:
            this_diff = second.last_blocked - first.last_blocked
            if this_diff and this_diff != last_diff:
                print('Diff:', this_diff, calc_mph(this_diff))
                last_diff = this_diff
        else:
            last_diff = None

        utime.sleep_ms(SAMPLE_INTERVAL_MS)


if __name__ == '__main__':
    main()
