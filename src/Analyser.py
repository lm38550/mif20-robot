import cv2
from cv2 import aruco
import numpy as np
import threading
import time
import utils


def get_pos_or_None(pos1, pos2):
    if pos1 is not None:
        return pos1
    if pos2 is not None:
        return pos2
    return None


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

        self.should_stop = threading.Event()

    def _get_roi_slice(self, frame, last_pos, matrix):
        if last_pos is None:
            return frame, (0, 0), (frame.shape[:2][1],frame.shape[:2][0])

        x, y = utils.cm_to_pixel(last_pos, matrix)
        h, w = frame.shape[:2]
        x1, x2 = max(0, x - self.margin), min(w, x + self.margin)
        y1, y2 = max(0, y - self.margin), min(h, y + self.margin)
        return frame[y1:y2, x1:x2], (x1, y1), (x2, y2)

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
        if self.ballcolor == "red":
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

    def _process_camera(self, frame, matrix, offset_y=0):
        # 1. Recherche du Robot
        robot_roi, robot_offset, robot_roi_max = self._get_roi_slice(frame, self.state.get_robot_pos(), matrix)
        robot_rpos, robot_rfront = self._find_robot(robot_roi)
        if robot_rpos is None:
            robot_rpos, robot_rfront = self._find_robot(frame)
            robot_offset = (0, 0)

        robot_cm_pos, robot_cm_front = None, None
        if robot_rpos is not None:
            robot_pos = utils.add_2d_coords(robot_rpos, robot_offset)
            robot_front = utils.add_2d_coords(robot_rfront, robot_offset)

            # Dessin de Debug pour le Robot
            if self.debug_frame is not None:
                abs_pos = (int(robot_pos[0]), int(robot_pos[1] + offset_y))
                abs_front = (int(robot_front[0]), int(robot_front[1] + offset_y))
                cv2.circle(self.debug_frame, abs_pos, 6, (0, 255, 0), -1)
                cv2.line(self.debug_frame, abs_pos, abs_front, (0, 255, 0), 2)
                cv2.rectangle(self.debug_frame,
                              (robot_offset[0], robot_offset[1] + offset_y),
                              (robot_roi_max[0], robot_roi_max[1] + offset_y),
                              (0, 255, 0), 2)

            robot_cm_pos = utils.pixel_to_cm(robot_pos, matrix)
            robot_cm_front = utils.pixel_to_cm(robot_front, matrix)

        # 2. Recherche de la Balle
        ball_roi, ball_offset, ball_roi_max = self._get_roi_slice(frame, self.state.get_ball_pos(), matrix)
        ball_rpos = self._find_ball(ball_roi)
        if ball_rpos is None:
            ball_rpos = self._find_ball(frame)
            ball_offset = (0, 0)

        ball_cm_pos = None
        if ball_rpos is not None:
            ball_pos = utils.add_2d_coords(ball_rpos, ball_offset)

            # Dessin de Debug pour la Balle
            if self.debug_frame is not None:
                abs_ball = (int(ball_pos[0]), int(ball_pos[1] + offset_y))
                cv2.circle(self.debug_frame, abs_ball, 8, (255, 0, 0), 2)
                cv2.rectangle(self.debug_frame,
                              (ball_offset[0], ball_offset[1] + offset_y),
                              (ball_roi_max[0], ball_roi_max[1] + offset_y),
                              (255, 0, 0), 2)

            ball_cm_pos = utils.pixel_to_cm(ball_pos, matrix)

        return robot_cm_pos, robot_cm_front, ball_cm_pos

    def run(self):
        while not self.should_stop.is_set():
            try:
                frame = self.receiver.get_last_frame()

                if frame is not None:
                    if self.debug:
                        self.debug_frame = frame.copy()

                    mid = frame.shape[0] // 2

                    res_top = self._process_camera(frame[:mid, :], self.VM_upcam, 0)
                    res_bottom = self._process_camera(frame[mid:, :], self.VM_downcam, offset_y=mid)

                    robot_pos = get_pos_or_None(res_top[0], res_bottom[0])
                    robot_front = get_pos_or_None(res_top[1], res_bottom[1])
                    ball_pos = get_pos_or_None(res_top[2], res_bottom[2])

                    if robot_pos is not None:
                        self.state.update_robot(robot_pos, robot_front)
                        #print(f"updated robot pos at {robot_pos}")

                    if ball_pos is not None:
                        self.state.update_ball(ball_pos)
                        #print(f"updated ball pos at {ball_pos}")

                else :
                    time.sleep(0.005)

            except Exception as e:
                print(f"[Analyser] Erreur: {e}")
                time.sleep(0.005)

    def stop(self):
        self.should_stop.set()
        self.join()
