import pygame as pg
import numpy as np

class Noise():
    '''A noisemap of a given sizeImg, cells and samples count'''
    
    def __init__(self, sizeImg:tuple, tilesPerSide:tuple, samplesPerTileSide:tuple, seed:int):
        def cubic(w) -> float: return (3 - 2*w ) * w * w
        #cubic interpolation
        def cubicD(w) -> float: return 6*w*(1-w)
        #derivative of cubic interpolation
        def derivModifier(w) -> float: return 1/(1+8*w)
        #an additional operation from earlier versions of the noise map
        
        np.random.seed(seed)
        #ensures consistent random generation

        self.sizeImg = sizeImg
        self.data = pg.Surface(sizeImg, 8)
        #Create an 8 bit per pixel surface of the same size

        self.gradientVectors = np.random.uniform(0.0, np.pi*2,(tilesPerSide[1]+1,tilesPerSide[0]+1))
        #Create a grid of vectors, one at every corner of every cell

        dataArray = pg.surfarray.pixels2d(self.data)
        #Pixel by pixel manipulation of the surface through an array
        
        self.samplesPerTileSide = samplesPerTileSide
        
        self.tileSize = (self.sizeImg[0] // tilesPerSide[0], self.sizeImg[1] // tilesPerSide[1])
        self.sampleSize = (self.tileSize[0] // samplesPerTileSide[0], self.tileSize[1] // samplesPerTileSide[1])
        #Get the size of a tile in the grid, and of a sample in a tile
        
        productMax = max(self.tileSize)/(2**0.5)
        #derivMax = 2.1213*max(self.tileSize)
        #These are the maximum values of the upcoming operations, needed for clamping to [0, 1]

        samplesPerTile = samplesPerTileSide[0]*samplesPerTileSide[1]
        for y in range(tilesPerSide[1]):
            for x in range(tilesPerSide[0]):
                corner1Angle = self.gradientVectors[y, x]
                corner2Angle = self.gradientVectors[y, x+1]
                corner3Angle = self.gradientVectors[y+1, x+1]
                corner4Angle = self.gradientVectors[y+1, x]
                #Get the random angles of every corner of a tile, radians as of now
                corner1Angle = pg.Vector2(np.cos(corner1Angle), np.sin(corner1Angle))
                corner2Angle = pg.Vector2(np.cos(corner2Angle), np.sin(corner2Angle))
                corner3Angle = pg.Vector2(np.cos(corner3Angle), np.sin(corner3Angle))
                corner4Angle = pg.Vector2(np.cos(corner4Angle), np.sin(corner4Angle))
                #Convert a 2D unit Vector
                corner1Position = pg.Vector2((x*self.tileSize[0], y*self.tileSize[1]))
                corner2Position = pg.Vector2(((x+1)*self.tileSize[0], y*self.tileSize[1]))
                corner3Position = pg.Vector2(((x+1)*self.tileSize[0], (y+1)*self.tileSize[1]))
                corner4Position = pg.Vector2((x*self.tileSize[0], (y+1)*self.tileSize[1]))
                #Get the position of all four corners
                
                for s in range(samplesPerTile):
                    point = corner1Position.copy()                                      #Start off from the top left
                    point += pg.Vector2(self.sampleSize[0]>>1, self.sampleSize[1]>>1)   #Offset by half a sample tile, because points on edges are null
                    point += pg.Vector2((s%samplesPerTileSide[0], int(s/samplesPerTileSide[0])))*self.sampleSize[0]
                    #TODO:this finds the next sample point innacurately, sampleSize[0] only, fine for squares
                    #Find the next point to calculate the height of

                    corner1Product = corner1Angle.dot(-(point - corner1Position))
                    corner2Product = corner2Angle.dot(-(point - corner2Position))
                    corner3Product = corner3Angle.dot(-(point - corner3Position))
                    corner4Product = corner4Angle.dot(-(point - corner4Position))
                    #Get the dot product of every corner angle with the distance vector from the sample point to that corner
                    
                    u = max(0.0, min(1.0, (point - corner1Position).x / self.tileSize[1]))
                    v = max(0.0, min(1.0, (point - corner1Position).y / self.tileSize[1]))
                    #Convert the relative sample point position to a value from 0 to 1
                    
                    #du = ((corner1Product-corner2Product+corner3Product-corner4Product)*(cubic(v)) + (corner2Product-corner1Product))*cubicD(u)
                    #dv = ((corner1Product-corner2Product+corner3Product-corner4Product)*(cubic(u)) + (corner4Product-corner1Product))*cubicD(v)
                    
                    u, v = cubic(u), cubic(v)   #Cubic is nicer than linear
                    
                    finalValue = pg.math.lerp(pg.math.lerp(corner1Product, corner2Product, u), pg.math.lerp(corner4Product, corner3Product, u), v)
                    #Intepolate between the dot products of the four corners to get the height at the sample point

                    #finalValueDeriv = 1#derivModifier((pg.Vector2(du, dv) / derivMax).length())
                    #finalValue = int(((finalValue + productMax)/(productMax*2))*finalValueDeriv*255)
                    
                    finalValue = int(((finalValue + productMax)/(productMax*2))*255)
                    finalValue = max(0, min(255, finalValue))
                    #Convert and clamp to a greyscale color value
                    
                    halfX = self.sampleSize[0]>>1
                    halfY = self.sampleSize[1]>>1
                    x0 = int(point.x) - halfX
                    x1 = int(point.x) + halfX
                    y0 = int(point.y) - halfY
                    y1 = int(point.y) + halfY
                    dataArray[x0:x1, y0:y1] = finalValue
                    #Write down the height value on the surface
