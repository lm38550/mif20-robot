import socket
import struct

class Sender:
    def __init__(self, robot_ip="10.42.0.27", robot_port=5000):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.robot_address = (robot_ip, robot_port)

    def send_packet(self, vx, vy, rot):
        packet = struct.pack('fff', vx, vy, rot)
        self.sock.sendto(packet, self.robot_address)

    def close(self):
        self.sock.close()