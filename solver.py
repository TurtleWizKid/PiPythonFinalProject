import numpy as np
import subprocess
import time
import copy
import os
import concurrent.futures
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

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
        keys = list(self.axes.keys())
        ind = keys.index(direction)
        #ind = (ind + 3) % 6
        key = keys[ind]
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

    def changeseq(self, sequence, matrix):
        keys = list(self.axes.keys())
        values = list(self.axes.values())

        for i in range(len(sequence)):
            rot = sequence[i]

            vec = self.axes[rot[0]]
            vec = tuple(np.array(vec) @ matrix)
            rot = keys[values.index(vec)] + rot[1]

            sequence[i] = rot

        #rint(f"After sequence change: {sequence}")
        return sequence

    def rotateseq(self, sequence): #Sequence is a list.
        for i in range(len(sequence)):
            rot = sequence[i]
            seqcorrect = True

            match rot[0]: #rot[0] is face, rot[1] is what direction it's rotated.
                case "L":
                    rot = "R" + rot[1]
                case "D":
                    rot = "U" + rot[1]
                case "B":
                    rot = "F" + rot[1]
                case __:
                    seqcorrect = False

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

            sequence[i] = rot
            if seqcorrect: #Sequence correction, because we can't turn the back faces.
                for j in range(rep):
                    sequence = self.changeseq(sequence, mat)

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

    def completecorner(self):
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

    def standardlyorient(self): #Rotate the cube so the left-down-back corner is at (-1, -1, -1).
        curback = self.findbackcorner()
        invback = self.minv(curback)

        self.orientationmatrix = self.mmult(invback, self.backpositions)
        for face in self.faces:
            face[0:3] = self.mmult(face[0:3], self.orientationmatrix)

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
    def __init__(self):
        pass

    def rotatecube(self, move, cube):
        cube.rotateseq([move])
        pass

    def loadface(self, face, pos, cube): #Loads a face into the cube.
        assert len(cube.faces) == 24
        for i in range(24):
            coord = cube.faces[i]
            if coord[3] == face and coord[0] == 0: #If it's an empty coord:
                newcoord = pos.append(face)
                cube.faces[i] = newcoord

        return cube

    def loadcorner(self, cube): #Loads a corner once rotated.
        #+1 -2 +1 Yellow. +1 -1 +2 Green. +2 -1 +1 Red.
        camcoords = {
            [0, -10]: [1, -2, 1], #These are x, y coordinates.
            [-10, 10]: [1, -1, 2],
            [10, 10]: [2, -1, 1]
        }

        colors = {
            [1, 0, 0]: "R", #Red
            [1, 1, 1]: "U", #White
            [0, 1, 0]: "F", #Green
            [1, 0.65, 0]: "L", #Orange
            [1, 1, 0]: "D", #Yellow
            [0, 0, 1]: "B" #Blue
        }

        #frame = picam2.capture_array()
        frame = None
        for key in camcoords:
            x = key[1]
            y = key[0]
            reccolor = frame[y-2:y+3, x-2:x+3].mean(axis=(0, 1))

            normval = max(list(reccolor)) #The highest value.
            reccolor = reccolor/normval #Normalizes the array.

            highscore = 0
            highvalue = None
            for color in colors.keys():
                score = math.abs(reccolor - color)
                if score > highscore:
                    highscore = score
                    highvalue = colors[color]

            cube = loadface(highvalue, key, cube)
            return cube

    def scancube(self, cube): #Cube is an empty RubiksCube object.
        for i in range(4):
            cube = loadcorner(self, cube)
            rotatecube("F.", cube)
        rotatecube("U2", cube)
        for i in range(2):
            rotatecube("F.", cube)
            cube = loadcorner(self, cube)
        rotatecube("R2", cube)
        for i in range(1): #I don't need the for loop, but I thought it would be more elegant.
            rotatecube("F.", cube)
            cube = loadcorner(self, cube)
        return cube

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

        cube.sequence = []
        oldperms = [cube] #Stands for permutations.

        starttime = time.perf_counter()
        solvedict = {}
        storefacelist = []

        level = 0
        progress = "0%"

        while level < depth:
            progress = 100*len(solvedict)/targetways
            progress = f"{progress:.2f}%"
            with ProcessPoolExecutor(max_workers=workers) as e:
                perms = []
                futures = []
                for cube in oldperms:
                    for face in ["R.", "R2", "R'", "U.", "U2", "U'", "F.", "F2", "F'"]:
                        futur = e.submit(self.processfacearrangement, (face, cube, starttime, progress))
                        futures.append(futur)

                print("Stage 1")
                perms = [futur.result() for futur in as_completed(futures)]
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
                for futur in as_completed(futures):
                    cube = futur.result()
                    num = cube.encodednum
                    seq = cube.sequence
                    
                    faces = tuple(map(tuple, cube.faces.tolist()))

                    solvedict[num] = seq
                    storefacelist.add(faces)
                    oldperms.append(cube)

                    self.showmetrics("C", seq, starttime, len(solvedict), targetways, None, num)

                    del cube
                    del seq
                    del num
                    del faces
                    
            print("Stage 5")
            level += 1

        timediff = time.perf_counter() - starttime
        seconds = timediff*9**(9-depth)
        timeval = seconds/(3600)
        print(f"Estimated time for all: {timeval:.4f} hours")

        print(f"{len(solvedict)} arrangements generated.")

    
        solvedict = dict(sorted(solvedict.items()))
        return solvedict
        
        ways = (7*6*5*4*3*2)*3**6
        with open("rubikscubesolutions.bin", "ab") as file:
            for i in range(ways):
                if i in solvedict:
                    data = solvedict[i]
                    self.encoded = 0
                    for op in data:
                        ind = "RUF".index(op[0])
                        self.donumberencoding(ind, 3)
                        ind = ".2'".index(op[1])
                        self.donumberencoding(ind, 3)

                    data = self.encoded.to_bytes(4, byteorder="big")
                else:
                    data = 0
                    data = data.to_bytes(4, byteorder="big")

                file.write(data)

        print(f"{len(solvedict)} arrangements saved.")

    def oldencodesequence(self, data):
        self.encoded = 0
        for op in data:
            ind = "RUF".index(op[0])
            self.donumberencoding(ind, 3)
            ind = ".2'".index(op[1])
            self.donumberencoding(ind, 3)

        data = self.encoded.to_bytes(4, byteorder="big")
        return data

    def donumberencoding(self, number, range):
        self.encoded *= range
        self.encoded += number
    
    def donumberdecoding(self, range): #Takes one block off.
        output = self.encoded % range
        if output == 0:
            output = 3
        self.encoded = (self.encoded - output)/range

        return int(output-1)

    def encodesequence(self, sequence):
        self.encoded = 0
        for block in sequence:
            face = block[0]
            rot = block[1]

            face = "RUF".index(face)
            rot = ".2'".index(rot)

            self.donumberencoding(face, 3)
            self.donumberencoding(rot, 3)

        return self.encoded

    def rdecodesequence(self):
        output = []
        while self.encoded != 0:
            immediate = self.donumberdecoding(3)
            mapped = ".2'"[immediate]
            block = mapped

            immediate = self.donumberdecoding(3)
            mapped = "RUF"[immediate]
            block = mapped + block

            output.append(block)

        output.reverse()
        return output

    def decodesequence(self):
        output = []
        while self.encoded != 0:
            immediate = self.donumberdecoding(3)
            mapped = "RUF"[immediate]
            block = mapped

            immediate = self.donumberdecoding(3)
            mapped = ".2'"[immediate]
            block = block + mapped

            output.append(block)
        return output

    def getsolution(self, cube):
        solvedict = self.bfsgeneratenumbers(cube, 4, 16)

        #num = cube.encodenumber()
        #solvedict = {num: []}
        
        with open("rubikscubesolutions.bin", "rb") as file:
            dataof0s = 0
            dataof0s = dataof0s.to_bytes(4, byteorder="little")
    
            for num in solvedict.keys():
                file.seek(num*4)
                solutionbytes = file.read(4)
    
                if solutionbytes != dataof0s:           
                    self.encoded = int.from_bytes(solutionbytes, byteorder="little")
                    decoded = self.rdecodesequence()

                    decoded.reverse()
                    completion = []
                    for move in ans:
                        face = move[0]
                        dir = move[1]
                    
                        dir = ".2'".index(dir)
                        dir = 2 - dir
                        dir = ".2'"[dir]
                    
                        completion.append(face + dir)

                    solution = solvedict[num]
                    for move in completion:
                        solution.append(move)
                        
                    print(f"Answer: {solution}")
                    return solution
                    '''
                    print(f"Raw bytes: {solutionbytes}")
                    self.encoded = int.from_bytes(solutionbytes, byteorder="little")
                    seq4 = solvedict[num]

                    print(f"Cube arrangement: {num}")
                    print(f"Encoded: {self.encoded}")
    
                    storedseq = self.decodesequence()

                    print(f"First part: {seq4}")
                    print(f"Second part: {storedseq}")

                    undid = self.encodesequence(storedseq)
                    print(f"Undone: {undid}")
                    break
                    '''

        '''
        #oldseq = ["R'", 'U.', 'R.', 'U.', 'F.', 'F.', 'R.', 'F.', 'F.']
        oldseq = ["F."]
        data = self.encodesequence(oldseq)
        data = self.encoded.to_bytes(4, byteorder="little")

        testcube = RubiksCube()
        testcube.solve()
        testcube.rotateseq(oldseq)
        encoded = testcube.encodenumber()

        print(f"Actual encoding: {encoded}")
        print(f"Attempt from generator: {data}")

        with open("testsolution.bin", "rb") as file:
            file.seek(0)
            output = file.read(4)
        print(f"Test bytes: {output}")

        with open("rubikscubesolutions.bin", "rb") as file:
            file.seek(0)
            output = file.read(4)

        print(f"File's bytes: {output}")
        self.encoded = int.from_bytes(output, byteorder="little")
        print(self.encoded)
        
        decoded = self.decodesequence()
        print(f"Decoded sequence: {decoded}")
        '''




#---------------------------------------------------------------------------------

if __name__ == "__main__":
    cube = RubiksCube()
    cube.solve()
    print(cube)
    cube.rotateseq(["R.", "U2", "F'", "F2", "L2"])


    #F R' U F2 U F U2 R' U 
    # , "R'", "U.", "F2", "U.", "F.", "U2", "R'", "U."

    #cube.standardlyorient()
    gen = SolvingMath()
    ans = gen.getsolution(cube)

    #ans = cube.changeseq(ans, cube.orientationmatrix)

    #gen.bfsgeneratenumbers(cube, 4, 16)
