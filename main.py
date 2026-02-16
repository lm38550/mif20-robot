from time import sleep

from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_C, OUTPUT_D, SpeedPercent, MoveTank
from ev3dev2.led import Leds

import sys
import termios
import tty
import select

def get_key():
    dr, dw, de = select.select([sys.stdin], [], [], 0)
    if dr:
        return sys.stdin.read(1)
    return None

leds = Leds()
leds.reset()

motors = [ LargeMotor(OUTPUT_A), LargeMotor(OUTPUT_C), LargeMotor(OUTPUT_D) ]

# tank_drives = { AC: MoveTank(OUTPUT_A, OUTPUT_C), AD = MoveTank(OUTPUT_A, OUTPUT_D), CD = MoveTank(OUTPUT_C, OUTPUT_D) }
# tank_drive = MoveTank(OUTPUT_A, OUTPUT_C)
# tank_drive.on_for_rotations(SpeedPercent(50), SpeedPercent(-50), 10)

old_settings = termios.tcgetattr(sys.stdin)

try:
    tty.setcbreak(sys.stdin.fileno())

    should_stop = False
    leds.set_color("LEFT", "RED")
    leds.set_color("RIGHT", "RED")

    print("Entering loop...")

    while not should_stop:
        key = get_key()

        if key:
            if key == "\x1b": # Test for escape
                should_stop = True
            elif key == "q":
                motors[0].on_for_rotations(SpeedPercent(-50), 1)
            elif key == "a":
                motors[0].on_for_rotations(SpeedPercent(50), 1)
            elif key == "s":
                motors[1].on_for_rotations(SpeedPercent(-50), 1)
            elif key == "z":
                motors[1].on_for_rotations(SpeedPercent(50), 1)
            elif key == "d":
                motors[2].on_for_rotations(SpeedPercent(-50), 1)
            elif key == "e":
                motors[2].on_for_rotations(SpeedPercent(50), 1)

    print("Exiting loop...")

    leds.set_color("LEFT", "GREEN")
    leds.set_color("RIGHT", "GREEN")
finally:
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
