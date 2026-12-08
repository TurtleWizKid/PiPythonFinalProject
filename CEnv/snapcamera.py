import sys
import numpy as np

from time import sleep
from picamera2 import Picamera2

cam = Picamera2()

while True:
  time.sleep(1)
  frame = cam.capture_array()

  np.save(sys.stdout.buffer, frame)
  sys.stdout.buffer.flush()
