from gpiozero import MotionSensor
from time import sleep
import sys

def main():
    pir = MotionSensor(23)
    try:
        watch_motion(pir)
    except KeyboardInterrupt:
        print("Exiting...")
        sys.exit(0)
    finally:
        pir.close()


def watch_motion(pir):
    for _ in range(20):
        if pir.motion_detected:
            print("Motion detected")
        else:
            print("No motion")
        sleep(1)

if __name__ == "__main__":
    main()