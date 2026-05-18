import cv2
from cv2 import aruco
import numpy as np
import threading
import time
import utils

class Analyser(threading.Thread):
    def __init__(self, receiver, state, VM_upcam, VM_downcam, aruco_id=7, stride=5, ballcolor=None, debug=False):
        super().__init__()
        if ballcolor is None:
            ballcolor = [[0, 150, 150], [0, 150, 150]]

        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_ARUCO_ORIGINAL)
        self.params = aruco.DetectorParameters()
        self.detector = aruco.ArucoDetector(self.aruco_dict, self.params)
        self.aruco_id = aruco_id

        self.VM_upcam = VM_upcam
        self.VM_downcam = VM_downcam

        self.stride = stride
        self.margin = 60

        self.last_frame_id = -1
        self.receiver = receiver
        self.state = state
        self.ballcolor = ballcolor

        self.debug = debug
        self.debug_frame = None

    def _get_roi_slice(self, frame, last_pos):
        if last_pos is None:
            return frame, (0, 0)

        x, y = last_pos
        h, w = frame.shape[:2]
        x1, x2 = max(0, x - self.margin), min(w, x + self.margin)
        y1, y2 = max(0, y - self.margin), min(h, y + self.margin)
        return frame[y1:y2, x1:x2], (x1, y1)

    def _find_robot(self, frame) -> tuple[tuple[float, float], tuple[float, float]] | tuple[None, None]:
        corners, ids, _ = self.detector.detectMarkers(frame)

        if ids is not None and self.aruco_id in ids.flatten():
            idx = np.where(ids.flatten() == self.aruco_id)[0][0]
            c = corners[idx][0]

            center = np.mean(c, axis=0)
            front = (c[0] + c[1])/ 2
            return center, front

        return None, None

    def _find_ball(self, frame) -> tuple[float, float] | None:
        stride_frame = frame[::self.stride, ::self.stride]
        hsv = cv2.cvtColor(stride_frame, cv2.COLOR_BGR2HSV)

        lower = np.array(self.ballcolor[0])
        upper = np.array(self.ballcolor[1])
        if self.ballcolor == "red":
            lower = np.array([0, 150, 150])
            upper = np.array([5, 255, 255])

        else:
            lower = np.array([95, 150, 150])
            upper = np.array([115, 255, 255])

        mask = cv2.inRange(hsv, lower, upper)

        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

        cnts, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        if cnts:
            c = max(cnts, key=cv2.contourArea)
            if cv2.contourArea(c) > 5:
                M = cv2.moments(c)
                if M["m00"] > 0:
                    bx = (M["m10"] / M["m00"]) * self.stride
                    by = (M["m01"] / M["m00"]) * self.stride
                    return bx, by

        return None

    def _process_camera(self, frame, matrix):
        robot_roi, robot_offset = self._get_roi_slice(frame, self.state.get_robot_pos())
        robot_rpos, robot_rfront = self._find_robot(robot_roi)

        robot_cm_pos, robot_cm_front = None, None
        if robot_rpos is not None:
            robot_pos = utils.add_2d_coords(robot_rpos, robot_offset)
            robot_front = utils.add_2d_coords(robot_rfront, robot_offset)
            robot_cm_pos = utils.pixel_to_cm(robot_pos, matrix)
            robot_cm_front = utils.pixel_to_cm(robot_front, matrix)

        ball_roi, ball_offset = self._get_roi_slice(frame, self.state.get_ball_pos())
        ball_rpos = self._find_ball(ball_roi)

        ball_cm_pos = None
        if ball_rpos is not None:
            ball_pos = utils.add_2d_coords(ball_rpos, ball_offset)
            ball_cm_pos = utils.pixel_to_cm(ball_pos, matrix)

        return robot_cm_pos, robot_cm_front, ball_cm_pos


    def run(self):
        while True:
            frame = self.receiver.get_last_frame()

            if frame is not None:
                mid = frame.shape[0] // 2

                res_top = self._process_camera(frame[:mid, :], self.VM_upcam)
                res_bottom = self._process_camera(frame[mid:, :], self.VM_downcam)

                robot_pos = res_top[0] or res_bottom[0]
                robot_front = res_top[1] or res_bottom[1]

                ball_pos = res_top[2] or res_bottom[2]

                if robot_pos:
                    self.state.update_robot(robot_pos, robot_front)

                if ball_pos:
                    self.state.update_ball(ball_pos)

                if self.debug:
                    self.debug_frame = frame.copy()

            else :
                time.sleep(0.005)