import sys
import time

def pc_main():
    from Receiver import Receiver
    from Analyser import Analyser
    from State import State
    from Controller import Controller
    from Sender import Sender
    import numpy as np

    state = State()
    receiver = Receiver(ip="", port=8080)

    try:
        data = np.load("data/matrices_calibration.npz")
        VM_upcam = data['VM_upcam']
        VM_downcam = data['VM_downcam']
    except:
        VM_upcam = np.eye(3)
        VM_downcam = np.eye(3)

    analyser = Analyser(receiver, state, VM_upcam, VM_downcam, debug=True)
    controller = Controller(state, deadzone_cm=8.0)
    sender = Sender(robot_ip="10.42.0.27", robot_port=5000)

    receiver.start()
    analyser.start()

    try:
        while True:
            vx, vy, rot = controller.compute_v()

            sender.send_packet(vx, vy, rot)

            time.sleep(0.05)

    finally:
        sender.send_packet(0.0, 0.0, 0.0)
        receiver.stop()
        sender.close()

def robot_main():
    from Robot import Robot
    robot = Robot(port=5000)
    robot.play_song()
    robot.receive_instructions()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        if mode == "pc":
            pc_main()
        elif mode == "robot":
            robot_main()
        else:
            print("Mode accepter 'pc' ou 'robot'")
    else:
        print("Utilisez python main.py pc ou python3 main.py robot")