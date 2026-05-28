import socket
import cv2
import numpy as np
import struct
import threading

class Receiver:
    def __init__(self, ip = "", port = 8080, max_packet_size = 1400):
        self.ip = ip
        self.port = port
        self.max_packet_size = max_packet_size

        # Create UDP socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((ip, port))

        self.last_frame = None
        self.lock = threading.Lock()
        self.running = threading.Event()
        self.thread = None

    def start(self):
        self.running = threading.Event()
        self.thread = threading.Thread(target = self._receive_loop, daemon = True)
        self.thread.start()
        print(f"Receiver started on {self.ip}:{self.port}")

    def stop(self):
        self.running.set()

        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except socket.error:
            pass
        
        self.sock.close()

        if self.thread:
            self.thread.join()

    def _receive_loop(self):
        data_buffer = {}
        current_frame_id = -1

        message_header = 4
        header_size = 8

        while not self.running.is_set():
            try:
                packet, addr = self.sock.recvfrom(self.max_packet_size)
                packet_id, frame_id = struct.unpack('II', packet[:header_size])
                payload = packet[header_size:]

                if frame_id != current_frame_id:
                    if current_frame_id != -1 and data_buffer:
                        self._assemble_frame(data_buffer, message_header, frame_id)
                    data_buffer = {}
                    current_frame_id = frame_id

                data_buffer[packet_id] = payload


            except socket.error:
                break
            except struct.error:
                break

    def _assemble_frame(self, data_buffer, messageHeader, frame_id):
        try:
            full_data = b''.join([data_buffer[i] for i in sorted(data_buffer)])
            frame_data = full_data[messageHeader:]
            frame_buffer = np.frombuffer(frame_data, dtype=np.uint8)
            frame = cv2.imdecode(frame_buffer,1)
            if frame is not None:
                with self.lock:
                    self.last_frame = frame

        except Exception as e:
            print(f"Erreur assemblage : {e}")

    def get_last_frame(self):
        with self.lock:
            tmp = self.last_frame
            self.last_frame = None
            return tmp
