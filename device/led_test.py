from gpiozero import LED
from time import sleep
import sys

def main():
    led = LED(26)
    try:
        flash_led(led)
    except KeyboardInterrupt:
        print("Exiting...")
        sys.exit(0)
    finally:
        led.close()


def flash_led(led):
    for _ in range(10):
        led.on()
        sleep(0.5)
        led.off()
        sleep(0.5)

if __name__ == "__main__":
    main()
