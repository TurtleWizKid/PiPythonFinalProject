import sys
import numpy as np

from time import sleep
from picamera2 import Picamera2

cam = Picamera2()
config = picam2.create_still_configuration()
cam.start(show_preview = False)

maindir = Path(__file__).resolve().parent.parent
targetimg = maindir / "PyEnv" / "camera.jpg"
while True:
    sleep(1)
    cam.switch_mode_and_capture_file(config, targetimg)
