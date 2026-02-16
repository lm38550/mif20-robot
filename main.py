from time import sleep

from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_C, OUTPUT_D, SpeedPercent, MoveTank
from ev3dev2.led import Leds
from ev3dev2.sound import Sound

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
leds.all_off()

sound = Sound()

MOTOR_FRONT = OUTPUT_A
MOTOR_LEFT = OUTPUT_C
MOTOR_RIGHT = OUTPUT_D

motors = {
    "FRONT": LargeMotor(MOTOR_FRONT),
    "LEFT": LargeMotor(MOTOR_LEFT),
    "RIGHT": LargeMotor(MOTOR_RIGHT)
}

tanks = {
    "FRONT_LEFT": MoveTank(MOTOR_FRONT, MOTOR_LEFT),
    "FRONT_RIGHT": MoveTank(MOTOR_FRONT, MOTOR_RIGHT),
    "LEFT_RIGHT": MoveTank(MOTOR_LEFT, MOTOR_RIGHT)
}
# tank.on_for_rotations(SpeedPercent(50), SpeedPercent(-50), 10)

"""
Extract from the doc for the LargeMotor::on_for_xxx methods:
https://sites.google.com/site/ev3devpython/learn-ev3-python/using-motors

brake:
    brake is a Boolean parameter, which means it can be either True or False. If it is True then once
    the motor completes its motion the motor will actively try to keep the motor in a fixed position.
    If brake is False then once the motor completes its motion the motor will coast gradually to a stop,
    slowed only by friction. brake is always True by default. brake is a keyword argument (a 'kwarg')
    so you do not need to include it in your motor command but if you do include you must include the
    name as well as the value, for example brake=False.

block:
    'Blocking' a program means making program execution pause until the current command has completed.
    Many v2 motor commands have a 'block' argument, and in almost every case block=True by default.
    The exception is the on() function, for which block=False by default. block is a keyword argument
    and therefore you do not necessarily have to include it in your code to run the command. If you
    don't include block=False then the default value block=True will be used (except for the on()
    function, for which block=False by default).
"""

def all_motors_on(front_speed, left_speed, right_speed, brake = False):
    motors["FRONT"].on(SpeedPercent(front_speed), brake, False)
    motors["LEFT"].on(SpeedPercent(left_speed), brake, False)
    motors["RIGHT"].on(SpeedPercent(right_speed), brake, False)

def all_motors_off(brake = False):
    motors["FRONT"].off(brake)
    motors["LEFT"].off(brake)
    motors["RIGHT"].off(brake)

terminal_settings = termios.tcgetattr(sys.stdin)
try:
    tty.setcbreak(sys.stdin.fileno())

    sound.play_file("rick.wav", 100, Sound.PLAY_NO_WAIT_FOR_COMPLETE)
    leds.set_color("LEFT", "RED")
    leds.set_color("RIGHT", "RED")

    speed_percent = 50
    rotation_count = 1
    should_brake = False
    should_block = False

    should_stop = False
    print("Entering loop...")

    while not should_stop:
        key = get_key()

        if key:
            if key == "\x1b": # Test for escape
                should_stop = True
            elif key == "q":
                motors["LEFT"].on_for_rotations(SpeedPercent(-speed_percent), rotation_count, should_brake, should_block)
            elif key == "a":
                motors["LEFT"].on_for_rotations(SpeedPercent(speed_percent), rotation_count, should_brake, should_block)
            elif key == "w":
                if motors["LEFT"].is_running:
                    motors["LEFT"].off(brake = True)
                else:
                    motors["LEFT"].on(SpeedPercent(speed_percent), should_brake, should_block)
            elif key == "s":
                motors["FRONT"].on_for_rotations(SpeedPercent(-speed_percent), rotation_count, should_brake, should_block)
            elif key == "z":
                motors["FRONT"].on_for_rotations(SpeedPercent(speed_percent), rotation_count, should_brake, should_block)
            elif key == "x":
                if motors["FRONT"].is_running:
                    motors["FRONT"].off(brake = True)
                else:
                    motors["FRONT"].on(SpeedPercent(speed_percent), should_brake, should_block)
            elif key == "d":
                motors["RIGHT"].on_for_rotations(SpeedPercent(-speed_percent), rotation_count, should_brake, should_block)
            elif key == "e":
                motors["RIGHT"].on_for_rotations(SpeedPercent(speed_percent), rotation_count, should_brake, should_block)
            elif key == "c":
                if motors["RIGHT"].is_running:
                    motors["RIGHT"].off(brake = True)
                else:
                    motors["RIGHT"].on(SpeedPercent(speed_percent), should_brake, should_block)

    print("Exiting loop...")

    leds.set_color("LEFT", "GREEN")
    leds.set_color("RIGHT", "GREEN")
finally:
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, terminal_settings)
