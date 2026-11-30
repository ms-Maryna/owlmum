import time

DHT_PATH = "/sys/bus/iio/devices/iio:device0/"


def read_value(name):
    with open(DHT_PATH + name) as f:
        return int(f.read()) / 1000


def main():
    attempt = 0
    success = 0
    print("Reading DHT22 every 2 seconds. Press Ctrl+C to stop.")
    try:
        while True:
            attempt += 1
            try:
                temp = read_value("in_temp_input")
                hum = read_value("in_humidityrelative_input")
                success += 1
                print(f"#{attempt}  OK   Temperature: {temp:.1f} C  Humidity: {hum:.1f} %")
            except OSError as error:
                print(f"#{attempt}  FAIL {error.strerror}")
            time.sleep(2)
    except KeyboardInterrupt:
        print(f"\nStopped. {success} of {attempt} readings worked.")


if __name__ == "__main__":
    main()