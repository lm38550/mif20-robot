import socket
import math
from event_codes import EventCodes

from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_B, OUTPUT_C, OUTPUT_D, SpeedPercent, MoveTank
from ev3dev2.led import Leds
from ev3dev2.sound import Sound

#### Server ####
HOST = "0.0.0.0"
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

leds = Leds()
leds.reset()

leds.set_color("LEFT", "ORANGE")
leds.set_color("RIGHT", "ORANGE")
print("Waiting for client...")
conn, addr = server.accept()
print("Client connected:", addr)
leds.set_color("LEFT", "GREEN")
leds.set_color("RIGHT", "GREEN")

#### Initialization ####
MOTOR_FRONT = OUTPUT_A
MOTOR_LEFT = OUTPUT_B
MOTOR_RIGHT = OUTPUT_C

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

sound = Sound()
sound.set_volume(10)

SONG = [
    'G4', 'A4', 'C5', 'A4', 'E5', 'E5', 'D5',
    'G4', 'A4', 'C5', 'A4', 'D5', 'D5', 'C5', 'B4', 'A4',
    'G4', 'A4', 'C5', 'A4', 'C5', 'D5', 'B4', 'A4', 'G4', 'G4', 'D5', 'C5',
]

def all_motors_on(front_speed, left_speed, right_speed, brake = False):
    motors["FRONT"].on(SpeedPercent(front_speed), brake, False)
    motors["LEFT"].on(SpeedPercent(left_speed), brake, False)
    motors["RIGHT"].on(SpeedPercent(right_speed), brake, False)

def all_motors_off(brake = False):
    motors["FRONT"].off(brake)
    motors["LEFT"].off(brake)
    motors["RIGHT"].off(brake)

buffer = ""

WHEEL_ANGLE = math.pi / 6.0

left_joystick_x = 0
left_joystick_y = 0
right_joystick_x = 0
right_joystick_y = 0

movement_angle = 0
movement_speed = 0

try:
    while True:
        data = conn.recv(256)
        if not data:
            break

        buffer += data.decode()

        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)

            event_code, value = line.split(",")
            event_code = EventCodes(int(event_code))
            value = int(value)

            if event_code == EventCodes.BUTTON_NORTH:
                pass
            elif event_code == EventCodes.BUTTON_SOUTH:
                if value == 1: # PRESSED
                    for note in SONG:
                        sound.play_note(note, 0.1, 10)
            elif event_code == EventCodes.BUTTON_EAST:
                if value == 1: # PRESSED
                    leds.set_color("LEFT", "RED")
                    leds.set_color("RIGHT", "RED")
                    sound.play_file(wav_file="/home/robot/code/data/horn.wav", play_type=Sound.PLAY_NO_WAIT_FOR_COMPLETE)
                    # sound.speak(text="This is a test", play_type=Sound.PLAY_NO_WAIT_FOR_COMPLETE)
                else: # RELEASED
                    leds.set_color("LEFT", "GREEN")
                    leds.set_color("RIGHT", "GREEN")
            elif event_code == EventCodes.BUTTON_WEST:
                pass
            elif event_code == EventCodes.JOYSTICK_LEFT_X:
                left_joystick_x = value
            elif event_code == EventCodes.JOYSTICK_LEFT_Y:
                left_joystick_y = value
            elif event_code == EventCodes.JOYSTICK_RIGHT_X:
                right_joystick_x = value
            elif event_code == EventCodes.JOYSTICK_RIGHT_Y:
                right_joystick_y = value
            elif event_code == EventCodes.SYNCHRONIZE_REPORT:
                if value == 1:
                    speed_front = 0.0
                    speed_left = 0.0
                    speed_right = 0.0

                    x = -left_joystick_x / 32768.0
                    y = -left_joystick_y / 32768.0

                    # movement_angle = (math.atan2(y, x) + WHEEL_ANGLE) % (math.pi * 2.0)
                    movement_angle = math.atan2(y, x)
                    movement_speed = 100 * min(math.sqrt(x * x + y * y), 1.0)

                    if movement_speed > 10:
                        cosine = math.cos(movement_angle)
                        sine = math.sin(movement_angle)

                        speed_front = -cosine
                        speed_right = 0.5 * cosine + 0.866 * sine
                        speed_left = 0.5 * cosine - 0.866 * sine

                        all_motors_on(movement_speed * speed_front, movement_speed * speed_left, movement_speed * speed_right)
                    else:
                        all_motors_off()
                elif value == 2:
                    x = right_joystick_x / 32768.0
                    y = -right_joystick_y / 32768.0
                    movement_speed = 100 * min(math.sqrt(x * x + y * y), 1.0)

                    if movement_speed > 10:
                        if x < 0:
                            all_motors_on(movement_speed, movement_speed, movement_speed)
                        else:
                            all_motors_on(-movement_speed, -movement_speed, -movement_speed)
                    else:
                        all_motors_off()
 
            last_event = event_code

finally:
    conn.close()

leds.reset()
