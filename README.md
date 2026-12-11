# Rubik's Cube Solver
This is a robot that instructs and assists the user with solving a 2x2 Rubik's Cube. It uses one servo to turn the cube and a camera to scan it, while the turning of the faces is done by the user.

The code that does the huge majority of the solving is solver.py, in PyEnv. See the lines at the bottom of that file for a general explanation of how it works.

# Building the Robot
Note: The "swing" servo assembly does not work to turn the cube, so the user must turn it themselves. Build directions for the swing servo are ~~crossed out~~, so you can ignore them, while the new directions are <ins>underlined</ins>, which you should follow.

## Materials
| | | | | |
| --- | --- | --- | --- | --- |
Set-up Raspberry Pi | DuPont jumper wires | 3D printed parts | Double-sided mounting tape (e.g. Gorilla)
Pi Camera with ribbon cable | 1x ES08MAII servo box (~~2x~~) | Superglue | Mouse & keyboard, or SSH
Raspberry Pi power supply | Electrical tape | Large baseplate | 2x2x2 Rubik's brand cube |

## Initial Build
1. 3D print all the parts in "Rubik's Cube Solver.stl". Use white filament for at least the main stalk.

   a. Remove supports.
   
   b. Superglue the plus-shaped axle to the bottom of the main stalk.

   c. Glue it as close to the center as you can.
   
3. Inspect the edge of the six-legged table, and find the two legs that slightly protrude from the top disc.

   a. Superglue the table to the baseplate, so that those legs face a large buildable area.

   b. Hook the hockey stick-shaped piece around the two legs and superglue it down.

   c. Place the stand holder over the hockey stick-shaped piece and superglue it down.
~~3. Using two **small black** screws in a servo box, screw the "swing" servo into the main stand, cord up.~~
4. Using two **large metal** screws in a servo box, screw on the diagonals the Pi Camera into the main stand.
5. Place the main stand in its holder.
6. Insert the main stalk through the six-legged table so the gear rests just above.
7. Get a second servo (the "spin" servo) out of the box.
   a. Screw the spin servo motor into its housing using two **small black** screws.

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
5. Tape the LED to the main stand, just above the camera.
6. Connect the camera to the Raspberry Pi.
7. Power on the Pi and activate the power terminal.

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
3. Use the large silver screws from now on.
~~4. Screw the longest servo horn to the 3D printed swing arm.~~

   ~~a. Screw the servo horn to the **swing** servo motor at the 3 o'clock position.~~
4. Screw the circular servo horn to the large gear.

   a. Note that four holes in the servo horn are one distance from the center, and four holes are another distance.

   b. Screw through two of the farther holes, opposite from each other.

   c. Screw the servo horn to the **spin** servo motor.
5. Place the servo against the hockey stick, between the main stand and the six-legged table.

   a. The gear should be towards the table.

6. Cut a rubber band, and superglue a short length to the hockey-stick-side of the servo housing.

   a. Superglue the other end to a leg of the table the hockey stick goes around.

   b. The servo should be pulled towards the six-legged table, so the gears always mesh.

   c. Make sure the Rubik's Cube and the servos are at the zero rotation.

## Running the Program
1. Power up the servos and Raspberry Pi, and SSH or log in.
2. Scramble the Rubik's Cube.
3. In PyEnv, run ../bin/pypy solver.py.

   a. When prompted, put the cube in the holder.
4. When the RGBLED lights up, turn the front of the cube:

   a. Red: CCW 90°
   
   b. Green: CW 90°
   
   c. Blue: 180°
   
   d. You have 3 seconds to perform each move.
5. The cube should be solved!

# Attribution
Plus-shaped axle: Blue_Leader_ on Thingiverse, https://www.thingiverse.com/thing:3918107
Gear shapes: stlgears.com.

RGB to CIELAB conversion code: bikz05, https://gist.github.com/bikz05/6fd21c812ef6ebac66e1
