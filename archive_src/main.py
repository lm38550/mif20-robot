import math

from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_B, OUTPUT_C, OUTPUT_D, SpeedPercent
from ev3dev2.led import Leds
from ev3dev2.sound import Sound

leds = Leds()
sound = Sound()

MOTOR_FRONT = OUTPUT_A
MOTOR_LEFT = OUTPUT_B
MOTOR_RIGHT = OUTPUT_C

motors = {
    "FRONT": LargeMotor(MOTOR_FRONT),
    "LEFT": LargeMotor(MOTOR_LEFT),
    "RIGHT": LargeMotor(MOTOR_RIGHT)
}

SONG = [
    [ 'G4', 0.5 ], [ 'A4', 0.5 ], [ 'C5', 0.5 ], [ 'A4', 2.0 ], [ 'E5', 2.0 ], [ 'E5', 2.0 ], [ 'D5', 2.0 ],
    [ 'G4', 0.5 ], [ 'A4', 0.5 ], [ 'C5', 0.5 ], [ 'A4', 2.0 ], [ 'D5', 2.0 ], [ 'D5', 2.0 ], [ 'C5', 2.0 ], [ 'B4', 1.0 ], [ 'A4', 2.0 ],
    [ 'G4', 0.5 ], [ 'A4', 0.5 ], [ 'C5', 0.5 ], [ 'A4', 2.0 ], [ 'C5', 2.0 ], [ 'D5', 1.0 ], [ 'B4', 2.0 ], [ 'A4', 1.0 ], [ 'G4', 2.0 ], [ 'G4', 1.0 ], [ 'D5', 2.0 ], [ 'C5', 2.0 ],
]

def get_speeds_for_angle(angle_deg):
    angle_rad = math.radians(angle_deg)

    cosine = math.cos(angle_rad)
    sine = math.sin(angle_rad)

    return [ -cosine,
            0.5 * cosine - 0.866 * sine,
            0.5 * cosine + 0.866 * sine ]

def all_motors_on(front_speed, left_speed, right_speed, brake = False):
    motors["FRONT"].on(SpeedPercent(front_speed), brake, False)
    motors["LEFT"].on(SpeedPercent(left_speed), brake, False)
    motors["RIGHT"].on(SpeedPercent(right_speed), brake, False)

def all_motors_on_for_rotations(rotations, front_speed, left_speed, right_speed, brake = False):
    motors["FRONT"].on_for_rotations(front_speed, rotations, brake, False)
    motors["LEFT"].on_for_rotations(left_speed, rotations, brake, False)
    motors["RIGHT"].on_for_rotations(right_speed, rotations, brake, False)

def all_motors_off(brake = False):
    motors["FRONT"].off(brake)
    motors["LEFT"].off(brake)
    motors["RIGHT"].off(brake)

def on_for_rotations_at_angle(rotations, speed, angle_deg, brake = False):
    speed_front, speed_left, speed_right = get_speeds_for_angle(angle_deg)

    all_motors_on_for_rotations(rotations, speed_front * speed, speed_left * speed, speed_right * speed, brake)

