import numpy as np
import matplotlib
import io
from time import sleep
from solver import SolverBot

print("Warning: Make sure the Rubik's Cube is not in the solver.")

bot = SolverBot(13, 12, True)
print("Robot registered.")

sleep(1)
print(bot.camera)
print(bot.camera.stdout)
print(bot.camout)


frame = np.load(io.BytesIO(bot.camera.stdout))
print(f"Frame taken: {len(frame)}")
matplotlib.pyplot.imshow(frame)
matplotlib.pyplot.show()

print("Press q to close.")
