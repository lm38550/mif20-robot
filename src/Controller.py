import math
import time

import utils

class Controller:
    def __init__(self, state, deadzone_cm=0.0, speed=2.0, rotational_speed=40):
        self.state = state
        self.last_calc : float = 0.0
        self.deadzone_cm = deadzone_cm

        self.speed = speed
        self.rot_speed = rotational_speed

        self.vx : float = 0.0
        self.vy : float = 0.0
        self.rot : float = 0.0

    def compute_v(self):
        if (self.state.get_last_robot_update() > self.last_calc or
            self.state.get_last_ball_update() > self.last_calc):
            return self.vx, self.vy, self.rot

        r_pos = self.state.get_robot_pos()
        r_front = self.state.get_robot_front()
        b_pos = self.state.get_ball_pos()
        if (r_pos is None or
            r_front is None or
            b_pos is None):
            return 0.0, 0.0, 0.0


        robot_front_vec = utils.sub_2d_coords(r_front, r_pos)
        if robot_front_vec is None:
            return
        theta = math.atan2(robot_front_vec[1], robot_front_vec[0])

        robot_ball_vec = utils.sub_2d_coords(b_pos, r_pos)
        if robot_ball_vec is None:
            return
        dist = math.sqrt(robot_ball_vec[0]**2 + robot_ball_vec[1]**2)

        if dist < self.deadzone_cm:
            global_v_x, global_v_y = 0.0, 0.0
        else:
            global_v_x = robot_ball_vec[0] * self.speed
            global_v_y = robot_ball_vec[1] * self.speed

        local_v_x = global_v_x * math.cos(theta) + global_v_y * math.sin(theta)
        local_v_y = -global_v_x * math.sin(theta) + global_v_y * math.cos(theta)

        target_angle = math.atan2(global_v_y, global_v_x)
        angle = target_angle - theta
        pi_angle = math.atan2(math.sin(angle), math.cos(angle))

        self.vx = utils.clamp(local_v_x, -100, 100)
        self.vy = utils.clamp(local_v_y, -100, 100)
        self.rot = utils.clamp(pi_angle * self.rot_speed, -100, 100)
        self.last_calc = time.time()

        return self.vx, self.vy, self.rot
