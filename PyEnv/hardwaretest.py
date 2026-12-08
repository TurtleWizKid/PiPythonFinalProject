from solver import SolverBot

print("Warning: Make sure the Rubik's Cube is not in the solver.")

bot = SolverBot(17, 27, True)
frame = np.load(self.camout)
matplotlib.pyplot.imshow(frame)
matplotlib.pyplot.show(frame)

print("Press q to close.")

bot.spin = 0
bot.swing = 0
bot.updateservos()