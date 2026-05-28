import struct
import socket
import math
from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_B, OUTPUT_C, SpeedPercent
from ev3dev2.led import Leds
from ev3dev2.sound import Sound

def clamp(value, min_value, max_value):
    return max(min_value, min(value, max_value))

class Robot:
    def __init__(self, port=5000):
        self.port = port
        self.running = False

        print("Led setup")
        self.leds = Leds()
        self.leds.reset()
        self.leds.set_color("LEFT", "ORANGE")
        self.leds.set_color("RIGHT", "ORANGE")

        print("Sound setup")
        self.sound = Sound()

        print("socket setup")
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("0.0.0.0", self.port))
        self.sock.settimeout(1.0)

        try:
            self.motors = {
                "FRONT": LargeMotor(OUTPUT_A),
                "LEFT": LargeMotor(OUTPUT_B),
                "RIGHT": LargeMotor(OUTPUT_C)
            }
        except Exception as e:
            print("PAS TOUS LES MOTEURS CONNECTES")
            self.sound.beep()
            raise e

    def play_song(self):
        self.sound.set_volume(10)

        SONG = [
            'G4', 'A4', 'C5', 'A4', 'E5', 'E5', 'D5',
            'G4', 'A4', 'C5', 'A4', 'D5', 'D5', 'C5', 'B4', 'A4',
            'G4', 'A4', 'C5', 'A4', 'C5', 'D5', 'B4', 'A4', 'G4', 'G4', 'D5', 'C5',
        ]

        for note in SONG:
            self.sound.play_note(note, 0.1)

    def set_motors_speeds(self, front, left, right, brake=False):
        self.motors["FRONT"].on(SpeedPercent(front), brake, block=False)
        self.motors["LEFT"].on(SpeedPercent(left), brake, block=False)
        self.motors["RIGHT"].on(SpeedPercent(right), brake, block=False)

    def stop_motors(self):
        for m in self.motors.values():
            m.off(brake=False)

    def receive_instructions(self):
        self.running = True
        self.leds.set_color("LEFT", "GREEN")
        self.leds.set_color("RIGHT", "GREEN")

        print("debut while")
        try:
            while self.running:
                try:
                    data, addr = self.sock.recvfrom(12)
                    print("message recu")
                    speed_front, speed_right, speed_left = struct.unpack('fff', data)

                    speed_front = clamp(speed_front, -100, 100)
                    speed_left = clamp(speed_left, -100, 100)
                    speed_right = clamp(speed_right, -100, 100)

                    print("puissance moteur max")
                    self.set_motors_speeds(speed_front, speed_left, speed_right, brake=False)

                except socket.timeout:
                    self.stop_motors()
                except KeyboardInterrupt:
                    self.stop_motors()
        except KeyboardInterrupt:
            self.stop_motors()
        finally:
            self.close()
            self.leds.set_color("LEFT", "RED")
            self.leds.set_color("RIGHT", "RED")

        return 0

    def close(self):
        self.running = False
        self.stop_motors()
        self.sock.close()
        self.leds.reset()
