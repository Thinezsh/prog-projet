
from random import Random

import pygame as pg
from pygame.font import Font
from game.core.node import Node
from game.gamedata.soldier_data import StatBuff



class CardGroupManager(Node):
    initial_groups:dict[int, StatBuff] = {}
    font:Font
    active_bonus:int = 0

    def __init__(self, position, parent, context:dict, rand:Random) -> None:
        self.font = Font(None, 24)
        for i in range(5):
            thing = [rand.randint(2,5) for j in range(3)]
            if thing[0]+thing[1]+thing[2] > 10:
                thing[2] = 0
            buff = StatBuff(1,0,0,0)
            randbuffname = rand.randint(0,3)
            match randbuffname:
                case 1:
                    buff = StatBuff(0,1,0,0)
                case 2:
                    buff = StatBuff(0,0,1,0)
                case 3:
                    buff = StatBuff(0,0,0,1)

            num = thing[0]*100 + thing[1]*10 + thing[2]
            if num in self.initial_groups:
                i -= 1
                continue
            self.initial_groups[num] = buff
        super().__init__(pg.Surface((100, 100)), position, parent, context)
        self.update_image()

    def update_image(self):
        self.surface = pg.Surface((200,100)).convert_alpha()
        self.surface.fill((0,0,0,0))
        i = 0
        for object in self.initial_groups:
            textdata = self.font.render(
                str(object) + " -> " + str(self.initial_groups[object]),
                True, (0,0,0)
            )
            self.surface.blit(textdata, (0, i*10))
            i += 1

    def draw(self, display: pg.Surface, context:dict):
        super().draw(display, context)
        if self.active_bonus != 0:
            textdata = self.font.render(
                str(self.initial_groups[self.active_bonus]),
                True, (0,0,0)
            )
            display.blit(textdata, (
                (display.get_width()-textdata.get_width())/2,
                display.get_height()*0.5
            ))
        return self.children

    def get_bonus_number(self, combos) -> int:
        number = 0
        for i in range(3):
            if len(combos) > i:
                number += len(combos[i])
            number *= 10
        number //= 10
        return number

    def update_bonus_from_area(self, combos):
        number = self.get_bonus_number(combos)
        # print(number)
        if number in self.initial_groups:
            self.active_bonus = number
        else:
            self.active_bonus = 0
