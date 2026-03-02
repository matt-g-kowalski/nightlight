import argparse
import time
import signal
import sys
from nightlight_hal import NightlightHAL
from nightlight import Nightlight


# Color definitions


def main(pin):
    nightlight_hal = NightlightHAL(pin)
    nightlight = Nightlight(nightlight_hal)

    def cleanup_and_exit(*args):
        nightlight_hal.clear_pixels()
        sys.exit(0)

    signal.signal(signal.SIGINT, cleanup_and_exit)
    signal.signal(signal.SIGTERM, cleanup_and_exit)

    while True:
        nightlight.display_scene()
        time.sleep(10)
   
 
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Nightlight.")
    parser.add_argument("--pin", type=str, required=True, help="The PIN number for the nightlight display.")
    args = parser.parse_args()
    main(args.pin)
