from time import sleep
import sys

TEMP_FILE = "/sys/bus/iio/devices/iio:device0/in_temp_input"
HUMIDITY_FILE = "/sys/bus/iio/devices/iio:device0/in_humidityrelative_input"

def main():
    try:
        read_climate()
    except KeyboardInterrupt:
        print("Exiting...")
        sys.exit(0)


def read_value(path):
    with open(path) as f:
        return int(f.read()) / 1000


def read_climate():
    for _ in range(10):
        try:
            temperature = read_value(TEMP_FILE)
            humidity = read_value(HUMIDITY_FILE)
            print(f"Temperature: {temperature:.1f} C  Humidity: {humidity:.1f} %")
        except OSError:
            print("Reading failed, trying again")
        sleep(3)

if __name__ == "__main__":
    main()