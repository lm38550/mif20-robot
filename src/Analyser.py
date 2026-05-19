import cv2
from cv2 import aruco
import numpy as np
import threading
import time
import utils

class Analyser(threading.Thread):
    def __init__(self, receiver, state, VM_upcam, VM_downcam, aruco_id=7, stride=2, ballcolor="red", debug=False):
        super().__init__()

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
        if self.ballcolor is "red":
            color = [[0, 40, 50], [18, 255, 255], [165, 10, 50], [179, 255, 255]]
        else:
            color =[[100, 40, 50], [110, 255, 255]]

        stride_frame = frame[::self.stride, ::self.stride]
        hsv = cv2.cvtColor(stride_frame, cv2.COLOR_BGR2HSV)

        if(self.ballcolor == "red"):
            lower1 = np.array([0, 40, 50])
            upper1 = np.array([18, 255, 255])
            lower2 = np.array([165, 10, 50])
            upper2 = np.array([179, 255, 255])

            mask1 = cv2.inRange(hsv, lower1, upper1)
            mask2 = cv2.inRange(hsv, lower2, upper2)

            mask = cv2.bitwise_or(mask1, mask2)

        else:
            lower = np.array([100, 40, 50])
            upper = np.array([110, 255, 255])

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
        if robot_rpos is None:
            robot_rpos, robot_rfront = self._find_robot(frame)
            robot_offset = (0, 0)

        robot_cm_pos, robot_cm_front = None, None
        if robot_rpos is not None:
            robot_pos = utils.add_2d_coords(robot_rpos, robot_offset)
            robot_front = utils.add_2d_coords(robot_rfront, robot_offset)
            robot_cm_pos = utils.pixel_to_cm(robot_pos, matrix)
            robot_cm_front = utils.pixel_to_cm(robot_front, matrix)


        ball_roi, ball_offset = self._get_roi_slice(frame, self.state.get_ball_pos())
        ball_rpos = self._find_ball(ball_roi)
        if ball_rpos is None:
            ball_rpos = self._find_ball(frame)
            ball_offset = (0, 0)

        ball_cm_pos = None
        if ball_rpos is not None:
            ball_pos = utils.add_2d_coords(ball_rpos, ball_offset)
            ball_cm_pos = utils.pixel_to_cm(ball_pos, matrix)

        return robot_rpos, robot_rfront, ball_rpos


    def run(self):
        while True:
            frame = self.receiver.test_get_last_frame()

            if frame is not None:
                mid = frame.shape[0] // 2

                res_top = self._process_camera(frame[:mid, :], self.VM_upcam)
                res_bottom = self._process_camera(frame[mid:, :], self.VM_downcam)

                robot_pos = res_top[0] or res_bottom[0]
                robot_front = res_top[1] or res_bottom[1]
                ball_pos = res_top[2] or res_bottom[2]

                if robot_pos:
                    self.state.update_robot(robot_pos, robot_front)
                    print("updated robot pos")

                if ball_pos:
                    self.state.update_ball(ball_pos)
                    print("updated ball pos")

                if self.debug:
                    self.debug_frame = frame.copy()
                    if self.debug_frame is not None:
                        cv2.imshow("Received Frame", self.debug_frame)

            else :
                time.sleep(0.005)