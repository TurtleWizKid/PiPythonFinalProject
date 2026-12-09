import numpy as np
import matplotlib
from time import sleep
from solver import SolverBot

print("Warning: Make sure the Rubik's Cube is not in the solver.")

bot = SolverBot(13, 12, True)
print("Robot registered.")

'''
frame = np.load(bot.camout)
print(f"Frame taken: {len(frame)}")
matplotlib.pyplot.imshow(frame)
matplotlib.pyplot.show()

print("Press q to close.")
'''
bot.scancube()
