from gpiozero import DigitalInputDevice
from time import sleep
import sys

def main():
    light = DigitalInputDevice(17)
    try:
        check_light(light)
    except KeyboardInterrupt:
        print("Exiting...")
        sys.exit(0)
    finally:
        light.close()


def check_light(light):
    for _ in range(10):
        if light.value:
            print("Light")
        else:
            print("Dark")
        sleep(1)

if __name__ == "__main__":
    main()