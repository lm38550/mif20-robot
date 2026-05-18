import threading
import time
from dataclasses import dataclass
from typing import Tuple, Optional

@dataclass
class State:
    def __init__(self):
        self.__robot_pos: Optional[Tuple[float, float]] = None
        self.__robot_front: Optional[Tuple[float, float]] = None
        self.__last_robot_update: float = 0.0

        self.__ball_pos: Optional[Tuple[float, float]] = None
        self.__last_ball_update: float = 0.0

        self.__lock = threading.Lock()

    def update_all(self, robot_pos, robot_front, ball_pos ):
        with self.__lock:
            self.__robot_pos = robot_pos
            self.__robot_front = robot_front
            self.__last_robot_update = time.time()

            self.__ball_pos = ball_pos
            self.__last_ball_update = time.time()

    def update_robot(self, robot_pos, robot_front):
        with self.__lock:
            self.__robot_pos = robot_pos
            self.__robot_front = robot_front
            self.__last_robot_update = time.time()

    def update_ball(self, ball_pos):
        with self.__lock:
            self.__ball_pos = ball_pos
            self.__last_ball_update = time.time()


    def get_robot_pos(self):
        with self.__lock:
            return self.__robot_pos

    def get_robot_front(self):
        with self.__lock:
            return self.__robot_front

    def get_last_robot_update(self):
        with self.__lock:
            return self.__last_robot_update

    def get_ball_pos(self):
        with self.__lock:
            return self.__ball_pos

    def get_last_ball_update(self):
        with self.__lock:
            return self.__last_ball_update

    def get_all(self):
        with self.__lock:
            return (self.__robot_pos,
                    self.__robot_front,
                    self.__last_robot_update,
                    self.__ball_pos,
                    self.__last_ball_update)
