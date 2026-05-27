import socket
import struct

class Sender:
    def __init__(self, robot_ip="10.42.0.27", robot_port=5000, local_port=5001):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(('', local_port))
        self.robot_address = (robot_ip, robot_port)

    def send_packet(self, speed_front, speed_right, speed_left):
        packet = struct.pack('fff', speed_front, speed_right, speed_left)
        #print("data unpacked : \nvx : ", vx, "\nvy : ", vy)
        self.sock.sendto(packet, self.robot_address)

    def close(self):
        self.sock.close()