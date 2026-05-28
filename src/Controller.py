import math
import time

import utils


class Controller:
    def __init__(self, state, deadzone_cm=0.0, speed=2.0, rotational_speed=40):
        self.state = state
        self.last_calc: float = 0.0
        self.deadzone_cm = deadzone_cm

        self.speed = speed
        self.rot_speed = rotational_speed

        self.vx: float = 0.0
        self.vy: float = 0.0

        self.left_joystick_x: float = 0.0
        self.left_joystick_y: float = 0.0
        self.right_joystick_x: float = 0.0
        self.right_joystick_y: float = 0.0

        self.speed_front: float = 0.0
        self.speed_left: float = 0.0
        self.speed_right: float = 0.0

        self.ABSOLUTE_DIRECTIONS = [
            [1, 0, -1], # -LEFT
            [0, 1, -1], # +FRONT
            [1, -1, 0], # -RIGHT
            [-1, 0, 1], # +LEFT
            [0, -1, 1], # -FRONT
            [1, -1, 0], # +RIGHT
        ]

        self.stop = (0.0, 0.0, 0.0)

    def compute_v_auto(self):
        if (self.state.get_last_robot_update() <= self.last_calc and
                self.state.get_last_ball_update() <= self.last_calc):
            return self.speed_front, self.speed_left, self.speed_right

        r_pos = self.state.get_robot_pos()
        r_front = self.state.get_robot_front()
        b_pos = self.state.get_ball_pos()
        if (r_pos is None
                or r_front is None
                or b_pos is None):
            return self.stop

        robot_front_vec = utils.sub_2d_coords(r_front, r_pos)
        if robot_front_vec is None:
            return self.stop
        theta = math.atan2(-robot_front_vec[1], robot_front_vec[0])

        robot_ball_vec = utils.sub_2d_coords(b_pos, r_pos)
        if robot_ball_vec is None:
            return self.stop
        dist = math.sqrt(robot_ball_vec[0] ** 2 + robot_ball_vec[1] ** 2)

        if dist < self.deadzone_cm:
            global_v_x, global_v_y = 0.0, 0.0
        else:
            global_v_x = (robot_ball_vec[0] / dist) * self.speed
            global_v_y = (robot_ball_vec[1] / dist) * self.speed

        local_v_x = global_v_x * math.cos(theta) + global_v_y * math.sin(theta)
        local_v_y = -global_v_x * math.sin(theta) + global_v_y * math.cos(theta)

        self.vx = utils.clamp(local_v_x, -100, 100)
        self.vy = utils.clamp(local_v_y, -100, 100)
        self.last_calc = time.time()

        self.speed_front = -self.vx
        self.speed_left = 0.5 * self.vx - 0.866 * self.vy
        self.speed_right = 0.5 * self.vx + 0.866 * self.vy

        return self.speed_front, self.speed_left, self.speed_right

    def compute_v_controller(self):
        # --- Translation (joystick gauche) ---
        x = self.left_joystick_x / 32768.0
        y = -self.left_joystick_y / 32768.0

        movement_angle = math.atan2(y, x)
        movement_speed = 100 * min(math.sqrt(x * x + y * y), 1.0)

        if movement_speed > 10:
            cosine = math.cos(movement_angle)
            sine = math.sin(movement_angle)

            # self.speed_front = -movement_speed * cosine
            # self.speed_right = -movement_speed * (-0.5 * cosine + 0.866 * sine)
            # self.speed_left = -movement_speed * (-0.5 * cosine - 0.866 * sine)

            # index = (int(round(movement_angle / (2.0 * math.pi / 6.0))) - 1) % 6

            movement_angle = movement_angle + 2.0 * math.pi if movement_angle < 0.0 else movement_angle
            movement_angle = movement_angle % (2.0 * math.pi)

            num_directions = len(self.ABSOLUTE_DIRECTIONS)
            index = int(movement_angle * num_directions / (2.0 * math.pi)) % num_directions
            print(self.ABSOLUTE_DIRECTIONS[index])
            self.speed_front = movement_speed * self.ABSOLUTE_DIRECTIONS[index][0]
            self.speed_left  = movement_speed * self.ABSOLUTE_DIRECTIONS[index][1]
            self.speed_right = movement_speed * self.ABSOLUTE_DIRECTIONS[index][2]
        else:
            # --- Rotation (joystick droit) ---
            rx = self.right_joystick_x / 32768.0
            ry = -self.right_joystick_y / 32768.0
            rot_speed = 100 * min(math.sqrt(rx * rx + ry * ry), 1.0)

            if rot_speed > 10:
                direction = -1 if rx < 0 else 1
                self.speed_front = direction * rot_speed
                self.speed_left = direction * rot_speed
                self.speed_right = direction * rot_speed
            else:
                self.speed_front = 0.0
                self.speed_left = 0.0
                self.speed_right = 0.0

        return self.speed_front, self.speed_left, self.speed_right
