from enum import Enum

class EventCodes(Enum):
    BUTTON_NORTH = 0
    BUTTON_SOUTH = 1
    BUTTON_EAST = 2
    BUTTON_WEST = 3

    JOYSTICK_LEFT_X = 4
    JOYSTICK_LEFT_Y = 5
    JOYSTICK_RIGHT_X = 6
    JOYSTICK_RIGHT_Y = 7

    SYNCHRONIZE_REPORT = 8
