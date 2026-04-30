
from random import Random

import pygame
from pygame.font import Font
from src.card_area import CardArea
from src.drawable import Drawable
from src.soldier_data import StatBuff


class CardGroupManager(Drawable):
    initial_groups:dict[int, StatBuff] = {}
    font:Font
    active_bonus:int = 0

    def __init__(self, rand:Random) -> None:
        self.font = Font(None, 32)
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

    def draw(self, screen: pygame.Surface):
        i = 0
        for object in self.initial_groups:
            textdata = self.font.render(
                str(object) + " -> " + str(self.initial_groups[object]),
                True, (0,0,0)
            )
            screen.blit(textdata, (self.x,self.y + i*20))
            i += 1
        if self.active_bonus != 0:
            textdata = self.font.render(
                str(self.initial_groups[self.active_bonus]),
                True, (0,0,0)
            )
            screen.blit(textdata, ((screen.get_width()-textdata.get_width())/2,screen.get_height()*0.5))

    def get_bonus_number(self, combos:list[list]) -> int:
        number = 0
        for i in range(3):
            if len(combos) > i:
                number += len(combos[i])
            number *= 10
        number //= 10
        return number

    def update_bonus_from_area(self, combos:list[list]):
        number = self.get_bonus_number(combos)
        # print(number)
        if number in self.initial_groups:
            self.active_bonus = number
        else:
            self.active_bonus = 0
