import numpy as np
import subprocess
import time
import copy
import os
import concurrent.futures
import sys
import matplotlib.pyplot
import random
import atexit
import colorsys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

pythonpath = "/usr/bin/python"

class RubiksCube:
    frontmatrix = [ #A CCW rotation of the front face.
        [0, 1, 0],
        [-1, 0, 0],
        [0, 0, 1],
    ]

    upmatrix = [ #A CCW rotation of the up face.
        [0, 0, -1],
        [0, 1, 0],
        [1, 0, 0],
    ]

    rightmatrix = [ #A CCW rotation of the right face.
        [1, 0, 0],
        [0, 0, 1],
        [0, -1, 0],
    ]

    backpositions = [ #The polarity of this may be wrong.
        [-2, -1, -1],
        [-1, -2, -1],
        [-1, -1, -2]
    ]

    axes = { #Coordinates are right, up, front, color.
        "R": (2,0,0), #I removed the 4th dimension to remedy "changeseq." If you get a matrix mismatch, it
        "U": (0,2,0), #might be this.
        "F": (0,0,2),
        "L": (-2,0,0),
        "D": (0,-2,0),
        "B": (0,0,-2),
    }

    cornerbinary = [[-1, -1, -1], [-1, -1, 1], [-1, 1, -1], [-1, 1, 1], [1, -1, -1], [1, -1, 1], [1, 1, -1], [1, 1, 1]]

    def __init__(self):
        self.faces = []
        for face in "RUFLDB":
            for i in range(4):
                self.faces.append([0,0,0,face])
        self.faces = np.array(self.faces, dtype = object)

    def __str__(self):
        string = "Faces of the Rubik's Cube: \n"
        for i in range(24):
            string += f"{i:02d}"
            row = []
            for val in self.faces[i]:
                try:
                    newval = int(round(float(val)))
                    if newval > 0:
                        newval = "+" + str(newval)
                    row.append(str(newval))
                except ValueError:
                    row.append(str(val))
            string += str(row)
            string += "\n"

            if i % 4 == 3:
                string += "\n"

        return string

    def printcorners(self):
        for corner in self.cornerbinary:
            print()
            print(f"Corner: {corner}")
            code = """
print(face)
                """

            self.matchcorner(corner, code)

    def makesolve(self, direction):
        assert list(self.axes.keys()) == list("RUFLDB")
        keys = list("RUFLDB")
        
        #ind = keys.index(direction)
        #ind = (ind + 3) % 6
        #key = keys[ind]
        key = direction

        coords = self.axes[key]

        pos = self.find2(coords)
        ins = coords[pos]
                
        coordset = [[-1,-1], [1,-1], [-1,1], [1,1]]
        for i in range(4):
            coordset[i].insert(pos, ins)
            coordset[i].append(direction)
            self.faces.append(coordset[i])
    
    def solve(self):
        self.faces = []
        for direction in "RUFLDB":
            self.makesolve(direction)
        self.faces = np.array(self.faces,dtype=object)




    def mmult(self, mat1, mat2):
        mat1 = np.array(mat1, dtype=object)
        mat2 = np.array(mat2, dtype=object)
        return mat1 @ mat2

    def minv(self, mat):
        mat = np.array(mat, dtype=float)
        mat = np.linalg.inv(mat)
        return np.round(mat, 5)


    def rotate(self, mat, face):
        for i in range(len(self.axes[face])):
            if self.axes[face][i] != 0:
                ind = i
                sgn = np.sign(self.axes[face][i])

        for i in range(len(self.faces)):
            if np.sign(self.faces[i][ind]) == sgn:
                self.faces[i][0:3] = self.mmult(self.faces[i][0:3], mat)

    def changeseq(self, sequence, matrix, start):
        keys = list(self.axes.keys())
        values = list(self.axes.values())

        for i in range(start, len(sequence)):
            rot = sequence[i]

            vec = self.axes[rot[0]]
            vec = tuple(np.array(vec) @ matrix)
            rot = keys[values.index(vec)] + rot[1]

            sequence[i] = rot

        #rint(f"After sequence change: {sequence}")
        return sequence

    def alignsequence(self, sequence): #Makes a sequence be in terms of R, U, and F.
        for i in range(len(sequence)):
            rot = sequence[i]
            seqcorrect = True

            match rot[0]: #rot[0] is face, rot[1] is what direction it's rotated.
                case "L":
                    rot = "R" + rot[1]
                    mat = self.rightmatrix
                case "D":
                    rot = "U" + rot[1]
                    mat = self.upmatrix
                case "B":
                    rot = "F" + rot[1]
                    mat = self.frontmatrix
                case __:
                    seqcorrect = False

            match rot[1]:
                case ".": #We rotate pieces counterclockwise, but
                    rep = 3 #cube rotations are done clockwise.
                case "2":
                    rep = 2
                case "'":
                    rep = 1
                case _:
                    raise Exception(f"Invalid direction: {rot[1]}")

            sequence[i] = rot
            if seqcorrect: #Sequence correction, because we can't turn the back faces.
                for j in range(rep):
                    sequence = self.changeseq(sequence, mat, i+1)

        return sequence

    def rotateseq(self, sequence): #Sequence is a list of R, U, and F.
        for i in range(len(sequence)):
            rot = sequence[i]
            seqcorrect = True

            match rot[0]:
                case "R":
                    mat = self.rightmatrix
                case "U":
                    mat = self.upmatrix
                case "F":
                    mat = self.frontmatrix
                case _:
                    raise Exception(f"Invalid face: {rot[0]}")

            match rot[1]:
                case ".": #We rotate pieces counterclockwise, but
                    rep = 3 #cube rotations are done clockwise.
                case "2":
                    rep = 2
                case "'":
                    rep = 1
                case _:
                    raise Exception(f"Invalid direction: {rot[1]}")

            for j in range(rep):
                self.rotate(mat, rot[0])
            #rint(f"After rotation {side}{dir}: \n {self.faces}")

    def find2(self, arr): #Finds the 2 or -2 in the vector.
        arr = list(arr)
        if 2 in arr:
            return arr.index(2)
        elif -2 in arr:
            return arr.index(-2)
        raise Exception(f"No 2s in vector {arr}")

    def getrotationparity(self, arr):
        parity = 0
        for i in range(len(arr)):
            row = arr[i]
            if row[self.find2(row)] == -2:
                parity = 1 - parity
        if parity == 0:
            parity = -1

        return parity

    def rotatecorner(self, arr): #A clockwise rotation.
        parity = self.getrotationparity(arr)

        new = []
        for i in range(len(arr)):
            row = arr[i]
            ind = self.find2(row)
            ind = (ind + parity) % 3 #Every time you traverse the corners of the cube, rotation direction flips.
            for j in range(len(arr)):
                if self.find2(arr[j]) == ind:
                    new.append(np.append(arr[j][0:3], row[3]))

        return np.array(new)

    def getcornerrot(self, array):
        array = np.array(array)
        array[array == -1] = 0
        array[array == 1] = 0
        assert len(array) == 3

        for i in range(len(array)):
            if array[i][3] in ("U", "D"):
                ind = i

        for i in range(3):
            ind2 = self.find2(array[ind])

            if ind2 == 1: #If U or D is where it should be:
                return i

            array = self.rotatecorner(array)

    def completecorner(self): #Completes the corner in left-down-back position.
        unsolved = copy.deepcopy(self.cornerbinary)

        self.facematches = 0
        parities = []
        for corner in self.cornerbinary:
            self.cornerarr = []

            code = """
self.cornerarr.append(face)
self.facematches += 1
            """
            self.matchcorner(corner, code)

            if len(self.cornerarr) > 0:
                rot = self.getcornerrot(self.cornerarr)
                parities.append(rot)

                unsolved.pop(unsolved.index(corner))

        parity = 0
        for i in parities:
            parity = (parity + i) % 3

        print(f"Last corner twist is: {parity}")
        #Turn unsolved coords into 0s and 2s. Find rotation from white/yellow to the unsolved white/yellow face, then rotate others.
        #-2, 0, 0
        #Look at coords with 0s (unsolved ones). Take a default list of coords, assigning to white/yellow the index where 2 is in pos 1, rotated to fit parity.
        #Then rotate cube with matrix.

        #Wait no, look at the binary combination of colors we haven't seen. Coords are given.

        unsolved = []
        for i in range(len(self.faces)):
            x = self.faces[i]
            if 0 in x:
                unsolved.append(x[3])
        assert len(unsolved) == 3
        assert set(unsolved) == set("LDB")
        #Get the coordinates of each of the colors. Get rotation parity from that
        #array. Based on rotation parity, either have up, right, front, or up, front, right.

        unsolvedarr = []
        for x in unsolved:
            unsolvedarr.append(self.axes[x])
        rotpar = self.getrotationparity(unsolvedarr)
        if rotpar == -1: #Swap right and front.
            tmp = unsolved[1]
            unsolved[1] = unsolved[2]
            unsolved[2] = tmp

        unsolvedarr = {}
        for x in unsolved:
            if x in "RL":
                ind = 0
            if x in "UD":
                ind = 1
            if x in "FB":
                ind = 2

            ind = (ind + parity) % 3
            unsolvedarr[x] = (self.backpositions[ind][0:3])

        for i in range(len(self.faces)):
            x = self.faces[i]
            if 0 in x:
                solution = unsolvedarr[x[3]]
                self.faces[i][0:3] = np.array(solution)
                #self.faces[i][3] = "X"

    def matchcorner(self, corner, code): #Execute code on faces matching a binary corner.
        for i in range(3):
            newcorner = list(corner)
            newcorner[i] = newcorner[i]*2

            for face in self.faces:
                if list(face[0:3]) == newcorner:
                    exec(code)

    def findbackcorner(self): #Output an array of values for the coords of the faces of the left-down-back corner.
        for corner in self.cornerbinary:
            self.matchfound = True
            self.findbackfaces = []

            code = """
self.findbackfaces.append(face)
if face[3] not in 'LDB':
    self.matchfound = False
            """
            self.matchcorner(corner, code)
            if self.matchfound:
                self.findbackfaces = sorted(self.findbackfaces, key=lambda x: x[3], reverse=True) 
                #The above sorts by last element, in L, D, B order.

                assert len(self.findbackfaces) == 3
                for i in range(3):
                    self.findbackfaces[i] = self.findbackfaces[i][0:3]
                return np.array(self.findbackfaces, dtype=object)
        raise Exception("Incomplete corner found")
        '''
        print("LDB corner not found, this is likely because it is the incomplete corner. Rotating cube....")
        assert len(cube.faces) == 24
        for i in range(24): #Rotates everything CCW through the right axis.
            cube.faces[i] = self.mmult(cube.faces[i], self.rightmatrix)
        '''

    def standardlyorient(self): #Rotate the cube so the left-down-back corner is at (-1, -1, -1).
        curback = self.findbackcorner()
        invback = self.minv(curback)

        self.orientationmatrix = self.mmult(invback, self.backpositions)
        for face in self.faces:
            face[0:3] = self.mmult(face[0:3], self.orientationmatrix)
        
        self.orientationmatrix = self.minv(self.orientationmatrix)

    def donumberencoding(self, number, range):
        self.encoded *= range
        self.encoded += number

    def encodenumber(self): #Encode the cube as a number. It does not have to be decoded.
        newbinary = copy.deepcopy(self.cornerbinary)
        newbinary.pop(0) #We know that the last corner will be -1, -1, -1, so exclude that.
        self.encoded = 0

        for i in range(1, 7): #Since the last corner is given, the second-to-last corner follows from only 6.
            #Stuff to encode each stage:
            #Is each face color positive or negative? Make that a binary number, but use the newbinary
            #index. Remove from index afterwards.
            #What is the rotation parity of the corner?

            cornerbinary = self.cornerbinary[i]
            self.cornernumber = [0, 0, 0] #Whether each face is positive or negative.
            self.cornerarray = [] #Represents all faces of that corner.

            code = """
if face[3] in "RUF":
    ind = "RUF".index(face[3])
    self.cornernumber[ind] = 1
elif face[3] in "LDB":
    ind = "LDB".index(face[3])
    self.cornernumber[ind] = -1

self.cornerarray.append(face)
            """

            self.matchcorner(cornerbinary, code)
            ind = newbinary.index(self.cornernumber)

            self.donumberencoding(ind, 8-i)
            newbinary.pop(ind)

            rot = self.getcornerrot(self.cornerarray)
            self.donumberencoding(rot, 3)

        return self.encoded

class SolverBot:
    def __init__(self, spinservoGPIO, swingservoGPIO, hardware):
        global pythonpath

        self.cube = RubiksCube() #A virtual representation of the cube inside the robot.

        self.hardware = hardware
        if not self.hardware:
            return
#        from gpiozero import AngularServo
#        from gpiozero.pins.pigpio import PiGPIOFactory
        from rpi_hardware_pwm import HardwarePWM
        from gpiozero import RGBLED

#        factory = PiGPIOFactory()

#        self.spinservoGPIO = spinservoGPIO
#        self.swingservoGPIO = swingservoGPIO

        self.led = RGBLED(red=16, green=20, blue=21)
        print(self.led)
        self.led.color = (0.25, 0.1, 0.1) #Flash for the camera

        self.spinservo = HardwarePWM(pwm_channel=0, hz=50, chip=0)
        self.swingservo = HardwarePWM(pwm_channel=1, hz=50, chip=0)
        self.spinservo.start(7.5)
        self.swingservo.start(7.5)

#        self.spinservo = AngularServo(self.spinservoGPIO, min_angle=0, max_angle=150)
#        self.swingservo = AngularServo(self.swingservoGPIO, min_angle=-7, max_angle=5, min_pulse_width=0.0005, max_pulse_width=0.0025, pin_factory=factory)

        self.currentdir = Path(__file__).resolve().parent
        cpythondir = self.currentdir.parent / "CEnv"
        cameraprog = cpythondir / "snapcamera.py"
      
        self.camera = subprocess.Popen( 
            [pythonpath, "-u", cameraprog],
            stdout = subprocess.PIPE,
        )
        atexit.register(self.cameracleanup)

        self.updateservos(True)
    def cameracleanup(self):
        if not self.hardware:
            return

        self.swingservo.stop()
        self.spinservo.stop()
        self.camera.terminate()

    def servoangleset(self, servo, angle, minangle=-75, maxangle=75, minpulse=600, maxpulse=2400):
        assert (angle >= minangle and angle <= maxangle)

        sentpulse = minpulse + (angle - minangle)*(maxpulse-minpulse)/(maxangle-minangle)
        cycle = (sentpulse/20000)*100
        servo.change_duty_cycle(cycle)

    def updateservos(self, reset=False):
        if reset:
            self.swing = -75

            self.spin = 0

        self.servoangleset(self.swingservo, self.swing)

        gearratio = 240/120 #2:1
        self.servoangleset(self.spinservo, (self.spin/gearratio - 60))

        time.sleep(0.01)

    def rotatecube(self, move): #Move must be on R, U, or F.
        if move[1] == "2":
            newmove = move[0] + "."
            self.rotatecube(newmove)
            self.rotatecube(newmove)
            return

        self.cube.rotateseq([move])

        if not self.hardware:
            return
        face = move[0]
        match move[1]:
            case ".":
                rot = 1 #Clockwise
            case "'":
                rot = -1

        assert abs(self.swing) == 75
        assert self.spin % 120 == 0
        if self.swing == rot*75: #Polarity is wrong
            self.spin = (self.spin + 60) % 240
            self.updateservos()
            self.swing = 0 - rot*75
            self.updateservos()

        match face:
            case "R":
                self.spin = 0
            case "U":
                self.spin = 120
            case "F":
                self.spin = 240
            case __:
                raise Exception("Invalid face in rotatecube for SolverBot")
        self.updateservos()
        
        self.swing = rot*75
        self.updateservos()
        pass

    def loadface(self, face, pos): #Loads a face into the cube.
        pos = list(pos)
        cube = self.cube
        assert len(cube.faces) == 24
        
        for i in range(24):
            coord = cube.faces[i]
            if coord[3] == face and coord[0] == 0: #If it's an empty coord:
                newcoord = pos.append(face)
                cube.faces[i] = newcoord

    def loadframe(self, preview=False): #Returns the most recent image from the picamera.
        path = self.currentdir / "camera.jpg"
        frame =  matplotlib.image.imread(path)

        if preview:
            matplotlib.pyplot.imshow(frame)
            matplotlib.pyplot.show()
        
        return frame

    def roott(self, t):
        if (t > 0.008856):
            return np.power(t, 1/3.0);
        else:
            return 7.787 * t + 16 / 116.0;

    def rgbtolab(self, rgb):
        #This code is from bikz05: https://gist.github.com/bikz05/6fd21c812ef6ebac66e1
        
        #Conversion Matrix
        matrix = [[0.412453, 0.357580, 0.180423],
                  [0.212671, 0.715160, 0.072169],
                  [0.019334, 0.119193, 0.950227]]
        
        # RGB values lie between 0 to 1.  
        for channel in rgb:
            assert channel <= 1
        cie = np.dot(matrix, rgb);
        
        cie[0] = cie[0] /0.950456;
        cie[2] = cie[2] /1.088754; 
        
        # Calculate the L
        L = 116 * np.power(cie[1], 1/3.0) - 16.0 if cie[1] > 0.008856 else 903.3 * cie[1];
        
        # Calculate the a 
        a = 500*(self.roott(cie[0]) - self.roott(cie[1]));
        
        # Calculate the b
        b = 200*(self.roott(cie[1]) - self.roott(cie[2]));
        
        #  Values lie between -128 < b <= 127, -128 < a <= 127, 0 <= L <= 100 
        return [L, a, b]

    def findcolor (self, reccolor, calib):
        colors = {
            (255, 0, 0): "R", #Red
            #(255, 0, 0): "R", #Also red
            (255, 255, 255): "U", #White
            (0, 255, 0): "F", #Green
            (255, 165, 0): "L", #Orange
            (255, 255, 0): "D", #Yellow
            (0, 0, 255): "B" #Blue
        }
        print("Uncalibrated: ", reccolor)

        #Color calibration
        assert len(reccolor) == 3
        for i in range(3):
            reccolor[i] = 0.9*reccolor[i]/calib[i]
        
        print("Unconverted: ", reccolor)
        reclab = self.rgbtolab(rgb)
        reclab[0] = 0 #Lightness doesn't matter

        bestscore = 10000000
        colorkey = None
        for hue in colors.keys():
            labhue = self.rgbtolab(hue)
            labhue[0] = 0
            
            score = 0 #Euclidean distance between colors in A and B (w/o square root.)
            for i in range(3):
                score += (reclab[i] - labhue[i])**2
                
            if score < bestscore:
                bestscore = score
                colorkey = hue

        print(colorkey)
        return colors[colorkey]

    def loadcorner(self): #Loads a corner once rotated.
        #-1 -1 +2 Front. -1 -2 +1 Down. -2 -1 +1 Left.
        camcoords = {
            (1000, 900): (-1, -1, 2), #These are x, y coordinates.
            (800, 1300): (-2, -1, 1),
            (1300, 1500): (-1, -2, 1)
        }


        if self.hardware:
            frame = self.loadframe(True)
        else:
            frame = np.zeros((100, 100, 3), dtype=np.uint8)

        x = 1000
        y = 2100
        calib = frame[y-2:y+3, x-2:x+3].mean(axis=(0, 1))/255
        print(f"White: {calib}")
        if 0 in calib:
            print("Error: Calibration white does not have enough of each color")
            exit()

        for key in camcoords:
            x = key[0]
            y = key[1]
            reccolor = frame[y-2:y+3, x-2:x+3].mean(axis=(0, 1))/255

            color = self.findcolor(reccolor, calib)
            #self.loadface(highvalue, camcoords[key])
        return

    def scancube(self):
        for i in range(4):
            self.loadcorner()
            self.rotatecube("F.", cube)
            
        self.rotatecube("U2", cube)
        for i in range(2):
            self.rotatecube("F.", cube)
            self.loadcorner()
            
        self.rotatecube("R2", cube)
        for i in range(1): #I don't need the for loop here, but I thought it would be more elegant.
            self.rotatecube("F'", cube)
            self.loadcorner()
            
        self.camera.terminate() #Stops it taking pictures.

class SolvingMath:
    def __init__(self):
        pass
    
    def processfacearrangement(self, input):
        face = input[0]
        cube = input[1]
        starttime = input[2]
        progress = input[3]

        newcube = copy.deepcopy(cube)
        newcube.rotateseq([face])
        newcube.sequence.append(face)

        self.showmetrics("G", newcube.sequence, starttime, progress=progress)

        return newcube

    def encodespecificcube(self, cube):    
        num = cube.encodenumber()
        cube.encodednum = num

        return cube

    def showmetrics(self, state, seq, starttime, leng=None, targetways=None, progress=None, extra=""):
        if progress == None:
            progressnum = 100*leng/targetways
            progressnum = f"{progressnum:.2f}%"
        else:
            progressnum = progress

        timediff = time.perf_counter() - starttime
        print(state, progressnum, seq, round(timediff, 5), extra)

    def bfsgeneratenumbers(self, cube, depth, workers):
        arrangementways = (7*6*5*4*3*2)*3**6

        targetways = arrangementways/(9**(2)) 
        #Very rough estimation, that because there are 9x the moves
        #at each stage, there will be 9x the arrangements to generate.
        #Therefore, if we only go to 9 moves out of 11, there should be
        #around 81x less arrangements.

        dataof0s = 0
        dataof0s = dataof0s.to_bytes(4, byteorder="little")

        cube.sequence = []
        oldperms = [cube] #Stands for permutations.

        starttime = time.perf_counter()
        storefacelist = []
        solutions = {}

        level = 0
        progress = "0%"

        while level < depth:
            progress = "None"
            with ProcessPoolExecutor(max_workers=workers) as e:
                futures = []
                for cube in oldperms:
                    for face in ["R.", "R2", "R'", "U.", "U2", "U'", "F.", "F2", "F'"]:
                        futur = e.submit(self.processfacearrangement, (face, cube, starttime, progress))
                        futures.append(futur)

                print("Stage 1")
                perms = [futur.result() for futur in as_completed(futures)]
                if level == 0:
                    perms.insert(0, cube)

            print("Stage 2")

            #Pruning
            ct = 0
            faces = cube.faces.tolist()

            storefacelist = set(storefacelist)
            while ct < len(perms):
                cube = perms[ct]

                faces = cube.faces.tolist()
                faces = tuple(map(tuple, faces))
                if faces in storefacelist:
                    perms.pop(ct)
                else:
                    ct += 1
            print("Stage 3")

            with ProcessPoolExecutor(max_workers=workers) as e:
                futures = []
                for cube in perms:
                    futur = e.submit(self.encodespecificcube, cube)
                    futures.append(futur)
                    self.showmetrics("S", cube.sequence, starttime, progress=progress)

                print("Stage 4")
                oldperms = []

                with open("rubikscubesolutions.bin", "rb") as file:
                    for futur in as_completed(futures):
                        cube = futur.result()
                        num = cube.encodednum
                        seq = cube.sequence
                        
                        faces = tuple(map(tuple, cube.faces.tolist()))
                        
                        file.seek(num*4)
                        solutionbytes = file.read(4)
                        if solutionbytes != dataof0s:
                            self.encoded = int.from_bytes(solutionbytes, byteorder="little")
                            decoded = self.rdecodesequence()

                            #return self.completesolution(seq, decoded) #Uncomment for the shortcut solution.
                            solutions[tuple(decoded)] = seq
                        
                        storefacelist.add(faces)
                        oldperms.append(cube)
    
                        self.showmetrics("C", seq, starttime, 0, targetways, None, num)
    
                        del cube
                        del seq
                        del num
                        del faces

            if len(solutions) > 0:
                shortest = [None]*12
                for solution in solutions.keys():
                    if len(solution) < len(shortest):
                        shortest = solution

                decoded = list(solution)
                #solutionseq = list(solutions[solution])
                return self.completesolution(solutions[solution], decoded)
                    
            print("Stage 5")
            level += 1

        timediff = time.perf_counter() - starttime
        seconds = timediff*9**(9-depth)
        timeval = seconds/(3600)
        print(f"Estimated time for all: {timeval:.4f} hours")

        raise Exception("No solution found.")
    
    def donumberdecoding(self, range): #Takes one block off.
        output = self.encoded % range
        if output == 0:
            output = 3

        self.encoded = (self.encoded - output)/range

        return int(output-1)

    def rdecodesequence(self):
        output = []

        while self.encoded != 0:
            immediate = self.donumberdecoding(3)
            mapped = ".2'"[immediate]
            block = mapped

            if self.encoded == 0:
                break

            immediate = self.donumberdecoding(3)
            mapped = "RUF"[immediate]
            block = mapped + block
            output.append(block)

        output.reverse()
        return output

    def completesolution(self, solutionseq, decoded):         
        decoded.reverse()
        completion = []
        for move in decoded:
            face = move[0]
            dir = move[1]
        
            dir = ".2'".index(dir)
            dir = 2 - dir
            dir = ".2'"[dir]
        
            completion.append(face + dir)

        for move in completion:
            solutionseq.append(move)
            
        print(f"Answer: {solutionseq}")
        return solutionseq  

    def getsolution(self, cube):
        cube.standardlyorient()
        solution = self.bfsgeneratenumbers(cube, 5, 16)
        cube.rotateseq(solution)

        solution = cube.changeseq(solution, cube.orientationmatrix, 0)
        print(f"Orientated: {solution}")

        testcube = RubiksCube()
        testcube.solve()

        if np.array_equal(cube.faces, testcube.faces):
            print("It works!")
        else:
            exit()
        
#---------------------------------------------------------------------------------

if __name__ == "__main__": #If solver.py is being run by itself, not imported:
    solver = SolverBot() #Define the solving robot. It contains a virtual cube that mirrors the physical one in the robot.
    solver.scancube() #Rotate motors to register what the cube looks like with the camera. The virtual cube gets rotated as the physical one does.
    print("Scan complete.")

    solver.cube.completecorner() #The robot can't see the bottom corner of the cube. Predict that.
    solver.cube.standardlyorient() #Each cube can be rotated 24 ways. This rotates it so that the blue-orange-yellow corner is always at the bottom.

    gen = SolvingMath() #Helps to find the solution.
    ans = gen.getsolution(solver.cube) 
    #The above finds the solution for the standardly-oriented cube.
    #It does this by going through some starting moves for the solution,
    #and checks if any lead to an arrangement the cube already has seen.
    #Many arrangements are stored in rubikscubesolutions.bin, along with
    #the sequence that led to them.

    #Once a sequence is found, from the input cube to a cube in rubikscubesolutions.bin, 
    #and from there to the solved state, the robot finds all starting sequences of the same
    #length, picking the one with the shortest ending sequence.

    #It then joins the starting and ending sequences to get from the input to solved.

    ans = self.changeseq(ans, self.orientationmatrix, 0) #Transform the input sequence to use the scanned cube's orientation.
    ans = solver.cube.alignsequence(ans) #We can only turn the "right", "up", and "front" faces, so modify the other rotations.
    print("Move sequence: {ans}")

    for move in ans:
        solver.rotatecube(move) #Make the solver robot find the solution.

    testcube = RubiksCube() #Create a virtual cube to test.
    testcube.solve() #Make all its faces solved. This does not find the sequence to solve it.
    if np.array_equal(solver.cube.faces, testcube.faces): #If the solver's virtual cube and the test cube have the same arrangement.
        print("The cube is solved!")
    else:
        exit() #It didn't work....
