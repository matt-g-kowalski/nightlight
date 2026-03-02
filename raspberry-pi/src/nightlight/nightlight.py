from datetime import datetime, time

class Nightlight:
    COLOURS = {
        "DEEP_BLUE": (10, 20, 80),
        "BLUE_PURPLE": (25, 30, 110),
        "INDIGO_VIOLET": (60, 30, 120),
        "MAGENTA_WARM": (140, 40, 90),
        "ORANGE_RED_GREEN": (200, 70, 30),
        "SUNSHINE": (255, 180, 30),
        "RED_AFTERGLOW": (180, 40, 20),
        "DAY_BLUE": (125, 125, 255),
        "GREEN_HILL": (0, 255, 0),
        "WHITE": (255, 255, 255),
    }

    # Keys are datetime.time objects
    SCENES = {
        time(0, 00):  ["DEEP_BLUE"] * 6,
        time(5, 00):  ["DEEP_BLUE"] * 6,
        time(6, 00):  ["RED_AFTERGLOW", "ORANGE_RED_GREEN", "MAGENTA_WARM", "INDIGO_VIOLET", "BLUE_PURPLE", "DEEP_BLUE"],
        time(8, 30):  ["GREEN_HILL", "SUNSHINE", "SUNSHINE", "SUNSHINE", "SUNSHINE", "GREEN_HILL"],
        time(12, 0):  ["GREEN_HILL", "SUNSHINE", "SUNSHINE", "SUNSHINE", "SUNSHINE", "GREEN_HILL"],
        time(19, 30):  ["RED_AFTERGLOW", "ORANGE_RED_GREEN", "MAGENTA_WARM", "INDIGO_VIOLET", "BLUE_PURPLE", "DEEP_BLUE"],
        time(20, 15):  ["DEEP_BLUE"] * 6
    }

    BRIGHTNESS = {
        time(0, 00): 0.05,
        time(5, 00): 0.05,
        time(6, 00): 0.2,
        time(8, 30): 0.35,
        time(12,00): 0.4,
        time(19,30): 0.1,
        time(20,15): 0.05,
    }

    def __init__(self, nightlight_hal):
        self.nightlight_hal = nightlight_hal

    @staticmethod
    def _minutes_since_midnight(t: time) -> int:
        return t.hour * 60 + t.minute

    @staticmethod
    def _lerp(a: int, b: int, t: float) -> int:
        return int(round(a + (b - a) * t))

    def _lerp_rgb(self, c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
        return (
            self._lerp(c1[0], c2[0], t),
            self._lerp(c1[1], c2[1], t),
            self._lerp(c1[2], c2[2], t),
        )

    def _scene_times_sorted(self):
        return sorted(self.SCENES.keys(), key=self._minutes_since_midnight)

    def _get_prev_next_scene(self, now: time):
        times = self._scene_times_sorted()
        now_m = self._minutes_since_midnight(now)
        mins = [self._minutes_since_midnight(t) for t in times]

        # find index of last scene time <= now
        prev_idx = 0
        for i, m in enumerate(mins):
            if m <= now_m:
                prev_idx = i
            else:
                break

        next_idx = (prev_idx + 1) % len(times)

        prev_time = times[prev_idx]
        next_time = times[next_idx]

        prev_m = mins[prev_idx]
        next_m = mins[next_idx]

        # handle wrap past midnight
        if next_m <= prev_m:
            next_m += 24 * 60
        if now_m < prev_m:
            now_m += 24 * 60

        span = max(1, next_m - prev_m)
        t = (now_m - prev_m) / span  # 0..1

        return prev_time, next_time, t

    def display_scene(self):
        now_time = datetime.now().time()
        prev_time, next_time, t = self._get_prev_next_scene(now_time)

        prev_scene = self.SCENES[prev_time]
        next_scene = self.SCENES[next_time]

        for i, (prev_name, next_name) in enumerate(zip(prev_scene, next_scene)):
            c1 = self.COLOURS[prev_name]
            c2 = self.COLOURS[next_name]
            rgb = self._lerp_rgb(c1, c2, t)
            self.nightlight_hal.display_row(f"ROW_{i+1}", rgb)

        prev_brightness = self.BRIGHTNESS[prev_time]
        next_brightness = self.BRIGHTNESS[next_time]
        brightness =  prev_brightness + (next_brightness-prev_brightness) * t
        print("Brightness is " + str(brightness))

        self.nightlight_hal.set_brightness(brightness)
        self.nightlight_hal.show()
