import sys


def pc_main():
    from Receiver import Receiver
    from Analyser import Analyser
    from State import State
    from Controller import Controller
    from Sender import Sender
    import readchar
    import utils
    import numpy as np
    import cv2
    import threading
    import inputs
    import time

    state = State()
    receiver = Receiver(ip="", port=8080)

    try:
        data = np.load("data/matrices_calibration.npz")
        VM_upcam = data['VM_upcam']
        VM_downcam = data['VM_downcam']
    except:
        VM_upcam = np.eye(3)
        VM_downcam = np.eye(3)

    analyser = Analyser(receiver, state, VM_upcam, VM_downcam, debug=True, ballcolor="blue")
    controller = Controller(state, deadzone_cm=8.0, speed=10)
    sender = Sender(robot_ip="10.42.0.27", robot_port=5000)

    receiver.start()
    analyser.start()

    should_stop = threading.Event()
    should_kill_gamepad_thread = threading.Event()
    auto_controlled = True

    def gamepad_loop():
        last_event = None

        while not should_kill_gamepad_thread.is_set():
            try:
                events = inputs.get_gamepad()

                for event in events:
                    if event.code == "ABS_X":
                        controller.left_joystick_x = event.state
                    elif event.code == "ABS_Y":
                        controller.left_joystick_y = event.state
                    elif event.code == "ABS_RX":
                        controller.right_joystick_x = event.state
                    elif event.code == "ABS_RY":
                        controller.right_joystick_y = event.state
                    last_event = event.code
            except inputs.UnpluggedError:
                print("No gamepad found")

        should_kill_gamepad_thread.clear()


    gamepad_thread = threading.Thread(target=gamepad_loop, daemon=True)

    def start_gamepad_thread():
        gamepad_thread.start()

    def stop_gamepad_thread():
        should_kill_gamepad_thread.set()
        gamepad_thread.join()

    def keyboard_loop():
        nonlocal auto_controlled

        while not should_stop.is_set():
            key = readchar.readkey()
            if key == 'q' or key == readchar.key.CTRL_C:
                print("Fermeture demandée par l'utilisateur.")
                should_stop.set()
            elif key == 'm':
                print("Changement mode de contrôle")
                auto_controlled = not auto_controlled
                if auto_controlled:
                    stop_gamepad_thread()
                else :
                    start_gamepad_thread()
                sender.send_packet(50.0, 50.0, 50.0)
                cv2.waitKey(100)
                sender.send_packet(0.0, 0.0, 0.0)

    keyboard_thread = threading.Thread(target=keyboard_loop, daemon=True)
    keyboard_thread.start()

    last_speed_front = 0
    last_speed_left = 0
    last_speed_right = 0

    try:
        while not should_stop.is_set():
            if auto_controlled:
                speed_front, speed_right, speed_left = controller.compute_v_auto()
            else:
                speed_front, speed_right, speed_left = controller.compute_v_controller()

            if speed_front != last_speed_front or speed_left != last_speed_left or speed_right != last_speed_right:
                sender.send_packet(speed_front, speed_right, speed_left)

            last_speed_front = speed_front
            last_speed_left = speed_left
            last_speed_right = speed_right

            if analyser.debug_frame is not None:
                r_pos_cm = state.get_robot_pos()
                b_pos_cm = state.get_ball_pos()

                if r_pos_cm is not None and b_pos_cm is not None:
                    ball_matrix = VM_upcam if b_pos_cm[1] > 195 else VM_downcam
                    robot_matrix = VM_upcam if r_pos_cm[1] > 195 else VM_downcam

                    r_pos_px = utils.cm_to_pixel(r_pos_cm, robot_matrix)
                    b_pos_px = utils.cm_to_pixel(b_pos_cm, ball_matrix)

                    cv2.line(analyser.debug_frame, r_pos_px, r_pos_cm - (controller.vx, controller.vy), (255,255,0), 3)


                cv2.imshow("Received Frame - Debug", analyser.debug_frame)

    except Exception as e:
        print("Exception:", e)
    finally:
        keyboard_thread.join()
        if not auto_controlled:
            stop_gamepad_thread()

        sender.send_packet(0.0, 0.0, 0.0)
        receiver.stop()
        sender.close()
        analyser.stop()

def test_main():
    from Receiver import Receiver
    from Analyser import Analyser
    from State import State
    from Controller import Controller
    from Sender import Sender
    import utils
    import numpy as np
    import cv2
    import time

    state = State()
    receiver = Receiver(ip="", port=8080)

    try:
        data = np.load("data/matrices_calibration.npz")
        VM_upcam = data['VM_upcam']
        VM_downcam = data['VM_downcam']
    except:
        VM_upcam = np.eye(3)
        VM_downcam = np.eye(3)

    analyser = Analyser(receiver, state, VM_upcam, VM_downcam, debug=True, ballcolor="blue")

    receiver.start()
    analyser.start()

    try:
        while True:
            if analyser.debug_frame is not None:
                r_pos_cm = state.get_robot_pos()
                b_pos_cm = state.get_ball_pos()

                if r_pos_cm is not None and b_pos_cm is not None:
                    ball_matrix = VM_upcam if b_pos_cm[1] > 195 else VM_downcam
                    robot_matrix = VM_upcam if r_pos_cm[1] > 195 else VM_downcam

                    r_pos_px = utils.cm_to_pixel(r_pos_cm, robot_matrix)
                    b_pos_px = utils.cm_to_pixel(b_pos_cm, ball_matrix)

                    if r_pos_px is not None and b_pos_px is not None:
                        cv2.line(analyser.debug_frame, b_pos_px, r_pos_px, color=(255,255,0), thickness=3)

                cv2.imshow("Received Frame - Debug", analyser.debug_frame)

            if cv2.waitKey(5) & 0xFF == ord('q'):
                print("Fermeture demandée par l'utilisateur.")
                break
    except:
        pass
    finally:
        receiver.stop()


def robot_main():
    from Robot import Robot
    robot = Robot(port=5000)
    robot.sound.beep()
    robot.sound.beep()
    robot.sound.beep()
    robot.sound.speak("start battle")
    robot.receive_instructions()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        if mode == "pc":
            pc_main()
        elif mode == "robot":
            robot_main()
        elif mode == "test":
            test_main()
        else:
            print("Mode accepter 'pc' ou 'robot'")
    else:
        print("Utilisez python main.py pc ou python3 main.py robot")
