# PiPythonFinalProject
The final project, a Rubik's Cube solver, of Raspberry Pis and Python.

# Building the Robot

Note: The "swing" servo assembly does not work to turn the cube, so the user must turn it themselves. Build directions for the swing servo are ~~crossed out~~, so you can ignore them, while the new directions are <ins>underlined</ins>, which you should follow.

## Materials
| | | | | |
| --- | --- | --- | --- | --- |
Set-up Raspberry Pi | DuPont jumper wires | 3D printed parts | Double-sided mounting tape (e.g. Gorilla)
Pi Camera with ribbon cable | 1x ES08MAII servo box (~~2x~~) | Superglue | Mouse & keyboard, or SSH
Raspberry Pi power supply | Electrical tape | Large baseplate | 2x2x2 Rubik's brand cube |

## Initial Build
1. 3D print all the parts in "Rubik's Cube Solver.stl".

   a. Remove supports.
   
   b. Superglue the plus-shaped axle to the bottom of the main stalk.
   
2. Inspect the edge of the six-legged table, and find the two legs that slightly protrude from the top disc.

   a. Superglue the table to the baseplate, so that those legs face a large buildable area.

   b. Hook the hockey stick-shaped piece around the two legs and superglue it down.

   c. Place the stand holder over the hockey stick-shaped piece and superglue it down.
~~3. Using two **small black** screws in a servo box, screw the "swing" servo into the main stand, cord up.~~
4. Using two **large metal** screws in a servo box, screw on the diagonals the Pi Camera into the main stand.
5. Insert the main stalk through the six-legged table so the gear rests just above.
6. Get a second servo (the "spin" servo) out of the box.

## Wiring
1. Connect ~~two~~ <ins>one</ins> jumper wire, one from each servo's 5V slot (red) to the left (plus) side of the USB inserts.

   a. Connect jumpers from the servo's ground (brown) to the right side of its USB insert.

   b. Slot the insert into a black USB 2.0 terminal on the Raspberry Pi.
2. Wire the ~~swing servo to BCM pin 18, and~~ the spin servo to BCM pin 19.
3. <ins>Wire an RGB LED to:
   a. Red -> GPIO 16
   b. Green -> GPIO 20
   c. Blue -> GPIO 21
   d. Anode or Cathode -> 3.3V or GND respectively. </ins>
4. Tape the LED to the main stand, just above the camera.
5. Connect the camera to the Raspberry Pi.
6. Power on the Pi and activate the power terminal.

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

   a. The servos should turn to 90 degrees, and a window should appear with a frame taken with the camera. The LED should turn white.
   
   b. Click the window to close it, and the servos should turn to 0 degrees, with the LED dark.
8. Power off the Pi and the power terminal, and unplug them.

## Build Completion
1. Cut 3 squares of mounting tape, each 3/4 by 3/4 inch.

   a. Attach each to the cube holder, with their corners touching the middle.

   b. After the squares are attached, dab their exposed sides with oil to decrease stickiness.
2. Place the Rubik's Cube in the main stalk.

   a. Confirm it can be pulled out, and doesn't take the mounting tape with it.

   b. Orient the Rubik's Cube so a flat side on its top (the front face) faces a direction. That direction should be parallel with the hockey stick.

   c. Do not leave the cube in the holder for more than an hour at a time.
5. Use the large silver screws from now on.
~~6. Screw the longest servo horn to the 3D printed swing arm.~~

   ~~a. Screw the servo horn to the **swing** servo motor at the 3 o'clock position.~~
6. Screw the circular servo horn to the large gear.
   a. Note that four holes in the servo horn are one distance from the center, and four holes are another distance.

   b. Screw through two of the farther holes, opposite from each other.

   c. Screw the servo horn to the **spin** servo motor.
   
   d. Tape the spin servo motor to the baseplate, against the hockey stick, so it meshes with the main stalk. Make sure both the motor and the Rubik's Cube are in the correct positions.
7. Tape the main stand to the baseplate so that:

   a. The swing arm's "hand" runs one cubelet deep.
   
   b. The center point of the hand's swing is just to the right of the right corner of the front face of the Rubik's Cube.

## Running the Program
1. Power up the servos and Raspberry Pi, and SSH or log in.
2. Scramble the Rubik's Cube.
3. In PyEnv, run ../bin/pypy solver.py.

   a. When prompted, put the cube in the holder. The robot should solve it.

# Attribution
The plus-shaped axle is from Blue_Leader_ on Thingiverse. Unfortunately, I've lost the original webpages for the gear and servo holder designs, but they are not mine.
