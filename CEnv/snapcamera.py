import sys
import numpy as np

from time import sleep
from picamera2 import Picamera2

cam = Picamera2()

while True:
    sys.stdout.buffer.flush()
    sleep(1)
    frame = cam.capture_array()

    np.save(sys.stdout.buffer, frame)
