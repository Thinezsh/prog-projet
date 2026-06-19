from __future__ import annotations
import pygame as pg
import numpy as np
from random import Random
from typing import Callable

from .noise import Noise
from .player import Player
from .character import PlayerCharacter, Character, SoldierCharacter
from .user_events import UserEvents
from .cards import SoldierCard

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import Game

class Board():
    '''Consists of a grid and an image to display'''

    #types of tiles in the world
    GRASS = 0
    MOUNTAIN = 1
    WATER = 2

    def __init__(self, gameObject:Game, sizeGrid:tuple, sizeImg:tuple):
        self.sizeGrid = np.array(sizeGrid)
        self.gridData = np.zeros(self.sizeGrid, np.uint8)
        self.fireData = np.zeros(self.sizeGrid, np.bool)
        self.pathData = np.zeros(self.sizeGrid, np.uint8)
        self.fogData = np.ones(self.sizeGrid, np.bool)
        #the board's tile data

        self.noiseMaps:list[Noise] = []
        #noise maps that could be generated and used for terrain, clouds, and more

        self.surface = pg.Surface(sizeImg, 0, 24).convert()
        self.sizeImg = sizeImg
        #the board's image data, to generate the world

        self.tileWidth = np.array((self.sizeImg[0]//self.sizeGrid[0], self.sizeImg[1]//self.sizeGrid[1]))
        #the width of a tile in the grid

        self.entities:list[Character] = []

        self.playerLocalIndex = 0
        self.numPlayers = 0
        self.gameObject = gameObject

    def is_our_turn(self) -> int:
        '''tells us if it is our turn'''

        turn = self.get_turn() % (self.numPlayers*2)
        #if 4 players, 0 through 7 with even numbers card phase, odd numbers soldier phase

        turn = turn // 2

        return self.playerLocalIndex == turn
    
    def get_phase(self) -> int:
        '''tells us the phase of whichever player's turn it is'''
        return self.get_turn() % 2
    
    def is_our_phase(self) -> bool:
        '''tells us if it is the board's phase'''
        return self.get_phase() == 1

    def handle(self, action:pg.event.Event) -> pg.event.Event|None:
        '''needs to handle map clicks and such'''
        answer:pg.event.Event|None = None
        match action.type:
            case UserEvents.BOARD_CLICK_LOCAL:
                answer = self.handle_click(action)
            case UserEvents.BOARD_CLICK_RESPONSE:
                answer = self.handle_click_response(action)
            case UserEvents.BOARD_MOVE_GET:
                answer = self.handle_move_get(action)
            case UserEvents.BOARD_PHASE_END_LOCAL:
                answer = self.handle_phase_end_local(action)
            case UserEvents.BOARD_PHASE_END_RESPONSE:
                answer = self.handle_phase_end_response(action)
            case UserEvents.BOARD_SUMMON_FETCH:
                answer = self.handle_summon_fetch(action)
            case UserEvents.BOARD_SUMMON_RESPONSE:
                answer = self.handle_summon_response(action)
            case UserEvents.BOARD_SUMMON_GET_FETCH:
                answer = self.handle_summon_get_fetch(action)
            case UserEvents.BOARD_PHASE_END_GET:
                print('OUCH', action.dict)
                #answer = self.handle_phase_end_get(action)
            case UserEvents.BOARD_PHASE_END_GET_RESPONSE:
                deadUnits = action.dict['dead']
                self.remove_dead(deadUnits)
            case _:
                pass
        return answer
    
    def handle_phase_end_get(self, action:pg.event.Event) -> None|pg.event.Event:
        self.do_end_turn_calculations(action.dict['player'])
        deadUnits = self.find_dead()
        action.dict['dead'] = [deadUnit.id for deadUnit in deadUnits]
        print('onzgilzuebg', action.dict['dead'])
        #print('onzgilzuebg', action.dict)
        return pg.event.Event(UserEvents.BOARD_PHASE_END_GET_RESPONSE, action.dict)

    def handle_summon_get_fetch(self, action:pg.event.Event) -> None|pg.event.Event:
        chara = SoldierCharacter(action.dict['position'], action.dict['card'])
        self.entities.append(chara)
        return
    
    def handle_summon_response(self, action:pg.event.Event) -> None|pg.event.Event:
        ''''''
        action.dict['player'] = self.playerLocalIndex
        return pg.event.Event(UserEvents.BOARD_SUMMON, action.dict)

    def handle_summon_fetch(self, action:pg.event.Event) -> None|pg.event.Event:

        cardToSummon = action.dict['card']

        if not (self.is_our_turn() and self.is_our_phase()):
            return None

        if cardToSummon.id in [entity.id for entity in self.entities]:
            return None
        
        cardsTeam = cardToSummon.team_id

        playerCharac = next((entity for entity in self.entities if entity.id == -cardsTeam-1))
        
        if playerCharac.position[1] == 0:
            return None
        
        character = SoldierCharacter((playerCharac.position[0], playerCharac.position[1]-1) , cardToSummon)
        self.entities.append(character)
        character.actionnable = False

        info = {}
        info['card'] = cardToSummon.id
        info['position'] = (playerCharac.position[0], playerCharac.position[1]-1)
        return pg.event.Event(UserEvents.BOARD_SUMMON_RESPONSE, info)

    def handle_phase_end_local(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handle the local player ending board phase'''
        info = {}
        
        if self.is_our_turn() and self.is_our_phase():
            info['status'] = True
            self.do_end_turn_calculations(self.playerLocalIndex)
            deadUnits = self.find_dead()
            info['dead'] = [deadUnit.id for deadUnit in deadUnits]
        else:
            info['status'] = False

        return pg.event.Event(UserEvents.BOARD_PHASE_END_RESPONSE, info)

    def get_adjacent_units(self, position:tuple) -> tuple[Character]:
        adjacent_squares = (
            (position[0], position[1]-1),
            (position[0]+1, position[1]),
            (position[0], position[1]+1),
            (position[0]-1, position[1])
        )
        adjacentUnits:list[Character] = []
        for unit in self.entities:
            if unit.position in adjacent_squares:
                adjacentUnits.append(unit)
        
        return adjacentUnits

    def do_end_turn_calculations(self, team:int):
        allies = [charac for charac in self.entities if charac.card.team_id == team]
        print(allies)
        for ally in allies:
            ally.actionnable = True
            #after the player ended their turn, their units can move again, but it's not their turn anymore
            adjacentUnits = self.get_adjacent_units(ally.position)
        
            match ally.card.data.weapon_type:
                case SoldierCard.WEAPON_MEDIC:
                    adjacentAllies = [adjacentUnit for adjacentUnit in adjacentUnits if adjacentUnit.card.team_id == team]
                    for adjAlly in adjacentAllies:
                        adjAlly.card.data.health += 4
                case _:
                    adjacentEnemies = [adjacentUnit for adjacentUnit in adjacentUnits if adjacentUnit.card.team_id != team]
                    for adjEnemy in adjacentEnemies:
                        adjEnemy.card.data.health -= ally.card.data.attack
                        print('DAMAGE!', adjEnemy.card.data.health)
        
        return

    def find_dead(self) -> list[Character]:
        dead:list[Character] = []

        for unit in self.entities:
            if unit.card.data.health < 1:
                print(unit.id, unit.card.data.health)
                dead.append(unit)
        
        return dead

    def remove_dead(self, deadUnits:list[int]) -> None:
        indexUnit = 0
        while indexUnit < len(self.entities):
            unit = self.entities[indexUnit]
            if unit.id in deadUnits:
                self.entities.pop(indexUnit)
            else:
                indexUnit += 1

    def handle_phase_end_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''see if we need to broadcast the board turn end'''
        action.dict['player'] = self.playerLocalIndex
        if action.dict['status'] == True:
            deadUnits = action.dict['dead']
            self.remove_dead(deadUnits)
            
            return pg.event.Event(UserEvents.BOARD_PHASE_END, action.dict)
        else:
            return None

    def handle_move_get(self, action:pg.event.Event) -> None:
        '''handle a move event from another player'''
        targetEntity:None|Character = next((entity for entity in self.entities if entity.id == action.dict['targetId']), None)

        if targetEntity == None:
            return
        
        targetEntity.position = action.dict['position']

        return
    
    def handle_move_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handle move events sent by other players'''
        
        targetEntity:None|Character = next((entity for entity in self.entities if entity.id == action.dict['targetId']), None)

        if action.dict['status'] != 'move' or targetEntity == None:
            return
        
        targetEntity.position = action.dict['position']

        return

    def handle_click(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles a click from the user'''
        is_at_position = lambda entity : entity.position[0] == action.dict['position'][0] and entity.position[1] == action.dict['position'][1]
        
        targetEntity:None|Character = next((entity for entity in self.entities if is_at_position(entity)), None)
        #find the entity clicked by the player
        
        info = {}
        if action.dict['targetId'] == None:
            #the local player clicked on a tile while not having previously clicked an ally
            if targetEntity != None and targetEntity.card.team_id == self.playerLocalIndex:
                #and clicked on an ally, return its id and show paths
                info['targetId'] = targetEntity.id
                info['status'] = 'select'
                self.show_path(targetEntity)

            elif targetEntity != None and targetEntity.card.team_id != self.playerLocalIndex:
                #yet if the player clicked on an enemy, there is nothing to be done
                info['targetId'] = None
                info['status'] = 'none'
            
            else:
                #if the player clicked on a blank tile, there is nothing to be done
                info['targetId'] = None
                info['status'] = 'none'

        else:
            #the local player clicked on a tile while having previously clicked on an ally
            if targetEntity == None and self.pathData[action.dict['position'][1], action.dict['position'][0]] != 0:
                #and the player clicked on an empty, accessible tile, move the character
                entityToMove = next((entity for entity in self.entities if entity.id == action.dict['targetId']), None)

                if entityToMove.actionnable == False or not (self.is_our_turn() and self.is_our_phase()):
                    info['targetId'] = action.dict['targetId']
                    info['status'] = 'none'
                #unless the character has already moved

                else:
                    entityToMove.position = action.dict['position']
                    entityToMove.actionnable = False

                    info['targetId'] = action.dict['targetId']
                    info['status'] = 'move'
                    info['position'] = action.dict['position']
                self.clear_path()
            
            elif targetEntity != None and targetEntity.id == action.dict['targetId']:
                #and he clicked the character he selected again, cancel ally click
                info['targetId'] = None
                info['status'] = 'unselect'
                self.clear_path()
            
            else:
                #if the player clicked on an occupied, enemy or inaccessible tile, do nothing
                info['targetId'] = action.dict['targetId']
                info['status'] = 'none'

        return pg.event.Event(UserEvents.BOARD_CLICK_RESPONSE, info)
    
    def clear_path(self) -> None:
        '''clear the paths grid'''
        self.pathData[:] = 0
        return None

    def show_path(self, character:Character) -> None:
        '''show all squares the unit can traverse from where he is'''
        
        self.clear_path()
        #reset the path array

        pathHeight, pathWidth = self.pathData.shape
        queue = [(character.position, character.data.speed+2)]
        #create a queue for filling potential paths
        while len(queue) != 0:
            #while the queue is not emptied
            nextItem = queue.pop(0)
            nextPos, nextValue = nextItem
            #take the next item
            
            self.pathData[nextPos[1], nextPos[0]] = nextValue
            #apply the value at the tile

            if nextValue == 1:
                continue
            #if spread far enough, don't propagate

            weight = 1
            if self.gridData[nextPos[1], nextPos[0]] == Board.MOUNTAIN:
                weight = 2
            elif self.gridData[nextPos[1], nextPos[0]] == Board.WATER:
                weight = 4
            #if the tile is a mountain, travel is twice as hard

            neighborValue = nextValue - weight

            if neighborValue <= 0:
                continue
            #if the neighbors will have a negative spread value, don't propagate

            neighborOffsets = [(0, -1), (1, 0), (0, 1), (-1, 0)]
            #otherwise, spread the values to the neighboring tiles
            for neighborOffset in neighborOffsets:

                neighborPosition = (nextPos[0] + neighborOffset[0], nextPos[1] + neighborOffset[1])
                #find the neighbor's position
                
                if neighborPosition[0] < 0 or neighborPosition[0] >= pathWidth or\
                    neighborPosition[1] < 0 or neighborPosition[1] >= pathHeight:
                    continue
                #stop if out of bounds

                if self.pathData[neighborPosition[1], neighborPosition[0]] != 0:
                    continue
                #stop if already filled

                queue.append((neighborPosition, neighborValue))

        return None
    
    def handle_click_response(self, action:pg.event.Event) -> None|pg.event.Event:
        '''handles the response of the board to see if we need to broadcast, etc'''
        match action.dict['status']:
            case 'none' | 'select' | 'unselect':
                return None
            case 'move':
                action.dict['player'] = self.playerLocalIndex
                return pg.event.Event(UserEvents.BOARD_MOVE, action.dict)
            case _:
                return None

    def generate_world(self, random:Random) -> None:
        '''generates a world using octaves of noise and the height resulting from them'''
        def height_to_grass_RGB(height:int) -> tuple:
            return (40,height,40)
        #convert a height value to an RGB value matching a grass tile

        def height_to_sea_RGB(height:int) -> tuple:
            return (int(20-(1/(height-90))*135), int(20-(1/(height-90))*149), 120-height)
        #convert a height value to an RGB value matching a sea tile

        def height_to_mountain_RGB(height:int) -> tuple:
            return ((height-130)*2, (height-130)*2, (height-130)*2)
        #convert a height value to an RGB value matching a mountain tile

        self.noiseMaps.append(Noise( self.sizeImg, (self.sizeGrid//4).tolist(), (4, 4), random.getrandbits(32) ))
        self.noiseMaps.append(Noise( self.sizeImg, (self.sizeGrid//2).tolist(), (2, 2), random.getrandbits(32) ))
        self.noiseMaps.append(Noise( self.sizeImg, (self.sizeGrid   ).tolist(), (1, 1), random.getrandbits(32) ))
        #create three noise maps of different scales in tile rows and samples

        dataArrayNoise1 = pg.surfarray.pixels2d(self.noiseMaps[0].data)
        dataArrayNoise2 = pg.surfarray.pixels2d(self.noiseMaps[1].data)
        dataArrayNoise3 = pg.surfarray.pixels2d(self.noiseMaps[2].data)
        #get three 2D arrays to obtain the heights of all noise maps

        dataArrayFinal  = pg.surfarray.pixels3d(self.surface)
        #array representing the final img

        #[j, i] is for grid, [y, x] is for image
        for j in range(self.sizeGrid[1]):
            y = j * self.tileWidth[1]
            y_end = y + self.tileWidth[1]
            for i in range(self.sizeGrid[0]):
                x = i * self.tileWidth[0]
                x_end = x + self.tileWidth[0]
                height = int(dataArrayNoise1[y, x]*0.7 + dataArrayNoise2[y, x]*0.2 + dataArrayNoise3[y, x]*0.1)
                #a height value obtained from weighted noise maps

                if height < 90:     #this is now water
                    dataArrayFinal[x: x_end, y: y_end] = height_to_sea_RGB(height)
                    self.gridData[j, i] = Board.WATER

                elif height < 150:  #these are now plains
                    dataArrayFinal[x: x_end, y: y_end] = height_to_grass_RGB(height)
                    self.gridData[j, i] = Board.GRASS

                else:
                    dataArrayFinal[x: x_end, y: y_end] = height_to_mountain_RGB(height)
                    self.gridData[j, i] = Board.MOUNTAIN

        return None

    def start(self, players:list[Player], playerLocalIndex:int, numPlayers:int, get_turn:Callable) -> None:
        '''postions players on board'''
        def position_iterator(n:int):
            '''generator that positions all the players'''
            match n:
                case 1:
                    yield (0, 0)
                case 2:
                    corner = ( int(self.sizeGrid[0] - 1), int(self.sizeGrid[1] - 1) )
                    yield (0, 0)
                    yield (1, 0)
                case 3:
                    corner = ( int(self.sizeGrid[0] - 1), int(self.sizeGrid[1] - 1) )   # 1    #
                    cornerPeak = (int(((3**0.5)/2)*corner[0]), corner[1]//2)            #    3 #
                                                                                        # 2    #
                    offset = (cornerPeak[0] + (corner[0])) // 2
                    #cornerPeak = (cornerPeak[0] + offset, cornerPeak[1])

                    yield (0, 0)
                    yield (0, corner[1])
                    yield cornerPeak        #equilateral triangle
                case 4:
                    corner = ( int(self.sizeGrid[0] - 1), int(self.sizeGrid[1] - 1) )
                    yield (0, 0)
                    yield corner
                    yield (corner[0], 0)
                    yield (0, corner[1])
        #positions players sequentially based on the number of players

        self.playerLocalIndex = playerLocalIndex
        self.numPlayers = numPlayers
        self.get_turn = get_turn

        positionner = iter(position_iterator(len(players)))
        for i, player in enumerate(players):
            character = PlayerCharacter(next(positionner), -i-1, player.team_id)
            self.entities.append(character)
            player.character = character
            #we create a character for each player and tie them to that character

        return
