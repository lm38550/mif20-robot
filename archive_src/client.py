import socket
from inputs import get_gamepad
from event_codes import EventCodes

#### Connect to server ####
REMOTE_HOST = "10.42.0.27"
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((REMOTE_HOST, PORT))

print("Connected to server.")

#### Initialization ####
# https://docs.kernel.org/input/gamepad.html
# https://docs.kernel.org/input/event-codes.html
LINUX_CODES_TO_EVENT_CODES = {
    "BTN_NORTH": EventCodes.BUTTON_NORTH,
    "BTN_SOUTH": EventCodes.BUTTON_SOUTH,
    "BTN_EAST": EventCodes.BUTTON_EAST,
    "BTN_WEST": EventCodes.BUTTON_WEST,

    "ABS_X": EventCodes.JOYSTICK_LEFT_X,
    "ABS_Y": EventCodes.JOYSTICK_LEFT_Y,
    "ABS_RX": EventCodes.JOYSTICK_RIGHT_X,
    "ABS_RY": EventCodes.JOYSTICK_RIGHT_Y,

    "SYN_REPORT": EventCodes.SYNCHRONIZE_REPORT,
}

last_event = None

#### Event Loop ####
try:
    while True:
        events = get_gamepad()

        for event in events:
            if event.code in LINUX_CODES_TO_EVENT_CODES:
                # for buttons, event.state is equal to 1 or 0 for pressed or released
                # for joysticks, event.state is in the range [-32768 ; -32767]

                event_data = event.state

                if event.code == "SYN_REPORT":
                    if last_event == "ABS_X" or last_event == "ABS_Y":
                        event_data = 1
                    elif last_event == "ABS_RX" or last_event == "ABS_RY":
                        event_data = 2
                    else:
                        continue

                event_data = f"{LINUX_CODES_TO_EVENT_CODES[event.code].value},{event_data}\n"
                client.sendall(event_data.encode())

            last_event = event.code

finally:
    client.close()
