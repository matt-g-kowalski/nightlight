import board
import neopixel




"""
Nightlight Hardware Abstraction Layer

Display letters and indexes
35 ....... 41
34 ....... 28
21 ....... 27
20 ....... 14
07 ....... 13
06 ....... 00
"""
class NightlightHAL:
    WIDTH = 7
    HEIGHT = 6
    NUM_LEDS = WIDTH * HEIGHT

    ROWS_TO_LEDS = {
        "ROW_1": (0, 6),
        "ROW_2": (7, 13),
        "ROW_3": (14, 20),
        "ROW_4": (21, 27),
        "ROW_5": (28, 34),
        "ROW_6": (35, 41),
    }

    def __init__(self, board_pin):
        self.pixels = neopixel.NeoPixel(getattr(board, board_pin), self.NUM_LEDS, brightness=0.05, auto_write=False)

    def display_row(self, row, color):
        start, end = NightlightHAL.ROWS_TO_LEDS[row]
        for i in range(start, end + 1):
            self.pixels[i] = color

    def cartesian_to_led_strip_index(self, x, y):
        if y % 2 == 0:
            row_index = NightlightHAL.NUM_LEDS - (y * NightlightHAL.WIDTH)
            index = row_index - (x + 1)
        else:
            row_index = NightlightHAL.NUM_LEDS - ((y + 1) * NightlightHAL.WIDTH)
            index = row_index + x
        if index < 0 or index >= NightlightHAL.NUM_LEDS:
            raise ValueError(f"Invalid x={x}, y={y}. Hardware only supports x=0-6, y=0-5")
        return index

    def set_pixel(self, x, y, color, width=12):
        index = self.cartesian_to_led_strip_index(x, y)
        self.pixels[index] = color

    def clear_pixels(self, show=True):
        self.pixels.fill((0, 0, 0))
        if show:
            self.pixels.show()

    def set_brightness(self, brightness):
        self.pixels.brightness = brightness

    def show(self):
        self.pixels.show()
