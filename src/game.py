from random import Random
from time import time

from src.bot import Bot
from src.card_group_manager import CardGroupManager
from src.player_ui import PlayerUI


class Game:
    state = 0
    player_1:PlayerUI
    player_2:PlayerUI
    bot:Bot
    rand:Random
    cardgroup:CardGroupManager

    def setup_game(self, scene, screen, font):
        self.rand = Random()
        self.rand.seed(time())

        self.player_1 = PlayerUI(False, True, font, self.rand, screen)
        scene.append(self.player_1)
        self.player_2 = PlayerUI(True, False, font, self.rand, screen)
        scene.append(self.player_2)

        self.cardgroup = CardGroupManager(self.rand)
        scene.append(self.cardgroup)

        self.bot = Bot(self.player_2)
        self.bot.group_manager = self.cardgroup
        scene.append(self.bot)
        self.player_1.card_area.on_reordered.append(self.cardgroup.update_bonus_from_area)
        self.player_1.ready.append(self.sortstate_player_ready)
    # opponent_area.on_reordered.append(cardgroup.update_bonus_from_area)
        return scene

    def sortstate_player_ready(self, player:PlayerUI):
        print("Received ready!")
        if player == self.player_1 and hasattr(self, "bot"):
            self.bot.reorder_cards()
            self.player_2.card_area.flip_area()
            self.cardgroup.update_bonus_from_area(self.player_2.card_area.check_combinations())
        else:
            print("not right...")
