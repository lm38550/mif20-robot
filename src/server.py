import socket
import math
from event_codes import EventCodes

from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_C, OUTPUT_D, SpeedPercent, MoveTank
from ev3dev2.led import Leds
from ev3dev2.sound import Sound

#### Server ####
HOST = "0.0.0.0"
PORT = 5000

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

print("Waiting for client...")
conn, addr = server.accept()
print("Client connected:", addr)

#### Initialization ####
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

def all_motors_on(front_speed, left_speed, right_speed, brake = False):
    motors["FRONT"].on(SpeedPercent(front_speed), brake, False)
    motors["LEFT"].on(SpeedPercent(left_speed), brake, False)
    motors["RIGHT"].on(SpeedPercent(right_speed), brake, False)

def all_motors_off(brake = False):
    motors["FRONT"].off(brake)
    motors["LEFT"].off(brake)
    motors["RIGHT"].off(brake)

buffer = ""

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
                pass
            elif event_code == EventCodes.BUTTON_EAST:
                pass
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

                    x = left_joystick_x / 32768.0
                    y = -left_joystick_y / 32768.0

                    movement_angle = math.atan2(y, x)
                    movement_speed = 100 * min(math.sqrt(x * x + y * y), 1.0)

                    if movement_speed > 20:
                        sync_report_value = "Left, angle: " + str(movement_angle) + ", speed: " + str(movement_speed)
                        cos_angle = math.cos(movement_angle)
                        sin_angle = math.sin(movement_angle)

                        speed_front = -movement_speed * cos_angle
                        speed_left = movement_speed * (0.5 * cos_angle - 0.866 * sin_angle)
                        speed_right = movement_speed * (0.5 * cos_angle + 0.866 * sin_angle)

                    all_motors_on(speed_front, speed_left, speed_right)
                elif value == 2:
                    x = right_joystick_x / 32768.0
                    y = -right_joystick_y / 32768.0
                    movement_speed = 100 * min(math.sqrt(x * x + y * y), 1.0)

                    if movement_speed > 20:
                        if x < 0:
                            all_motors_on(movement_speed, movement_speed, movement_speed)
                        else:
                            all_motors_on(movement_speed, movement_speed, movement_speed)
                    else:
                        all_motors_off()
 
            last_event = event_code

finally:
    conn.close()
