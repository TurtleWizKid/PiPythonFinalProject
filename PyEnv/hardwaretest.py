import numpy as np
import matplotlib
import io
from time import sleep
from solver import SolverBot

print("Warning: Make sure the Rubik's Cube is not in the solver.")

bot = SolverBot(13, 12, True)
print("Robot registered.")

sleep(1)

#bot.swing = 75
#bot.updateservos()

#sleep(3)
#bot.swing = -75
#bot.updateservos()
bot.loadcorner()
