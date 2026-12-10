# PiPythonFinalProject
The final project, a Rubik's Cube solver, of Raspberry Pis and Python.

# Building the Robot
## Materials
| | | | | |
| --- | --- | --- | --- | --- |
Set-up Raspberry Pi | DuPont jumper wires | 3D printed parts |
Pi Camera with ribbon cable | 2x ES08MAII servo box | Superglue | Mouse & keyboard, or SSH
Raspberry Pi power supply | Large baseplate | Duct tape | 2x2x2 Rubik's Cube |

## Initial Build
1. 3D print all the parts in "Rubik's Cube Solver.stl".

   a. Remove supports.
   
   b. Glue the cylinder to the bottom of the main stalk.
   
   c. Glue the six-legged table to the middle of the baseplate.
3. Using two **small black** screws in a servo box, screw the "swing" servo into the main arm, cord up.
4. Using two **large metal** screws in a servo box, screw on the diagonals the Pi Camera into the main arm.
5. Insert the main stalk through the six-legged table so the gear rests just above.
6. Get a second servo (the "spin" servo) out of the box.

## Wiring
1. Connect two jumper wires, one from each servo's 5V slot (red) to the left (plus) side of the USB inserts.

   a. Connect jumpers from the servo's ground (brown) to the right side of their USB insert.

   b. Insert the part into the black USB 2.0 terminal on the Raspberry Pi.
2. Wire the swing servo to BCM pin 18, and the spin servo to BCM pin 19.
3. Connect the camera to the Raspberry Pi.
4. Power on the Pi and activate the power terminal.

## Software Config
1. Log or SSH in to the Raspberry Pi.
2. Run ```sudo apt install -y python3-picamera2``` to install the global camera library.
3. Open your Raspberry Pi's config file: ```sudo nano /boot/firmware/config.txt```.

   a. Press the down arrow key to go to the very bottom, then add: ```dtoverlay=pwm-2chan```.

   b. This should allow steadier PWM timing using hardware.
5. Clone the repo with ```git clone https://github.com/TurtleWizKid/PiPythonFinalProject/```.

   a. A new folder should be created inside your current one.
6. Enter and activate the venv with ```cd PiPythonFinalProject/PyEnv; source ./bin/activate```.
7. Test and reset what you have built with ```../bin/pypy hardware.py```.

   a. The servos should turn to 90 degrees, and a window should appear with a frame taken with the camera.
   
   b. Click the window to close it, and the servos should turn to 0 degrees.
8. Power off the Pi and the power terminal, and unplug them.

## Build Completion
1. Mark any direction on the baseplate out from the main stalk.
2. Place the Rubik's Cube in the main stalk.

   a. Orient the Rubik's Cube so a flat side on its top (the front face) will face the direction marked on the baseplate.
3. Use the large silver screws from now on.
4. Screw the longest servo horn to the 3D printed swing arm.

   a. Screw the servo horn to the **swing** servo motor at the 3 o'clock position.
5. Screw the circular servo horn to the large gear.
   a. Note that four holes in the servo horn are one distance from the center, and four holes are another distance.

   b. Screw through two of the farther holes, opposite from each other.

   c. Screw the servo horn to the **spin** servo motor.
   
   d. Mount the spin servo motor to the baseplate so it meshes with the main stalk. Make sure both the motor and the Rubik's Cube are in the correct positions.
7. Make a loop of duct tape, sticky side out, and attach one side to the foot of the main arm.
8. Tape the main arm to the baseplate so that:

   a. The swing arm's "hand" runs half the length of the cube deep.
   
   b. The center point of the hand's swing is just to the right of the right corner of the front face of the Rubik's Cube.

## Running the Program
1. Power up the servos and Raspberry Pi, and SSH or log in.
2. Scramble the Rubik's Cube.
3. In PyEnv, run ../bin/pypy solver.py.

   a. When prompted, put the cube in the holder. The robot should solve it.

# Attribution
The plus-shaped axle is from Blue_Leader_ on Thingiverse. All other parts and code were made by me.
