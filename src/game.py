from random import Random
from time import time

from src.card import Card
from src.card_area import CardArea
from src.card_group_manager import CardGroupManager
from src.deck import Deck
from src.player_ui import PlayerUI


def setup_game(scene, screen, font):
    rand = Random()
    rand.seed(time())

    player_1:PlayerUI = PlayerUI(False, True, font, rand, screen)
    scene.append(player_1)
    player_2:PlayerUI = PlayerUI(True, False, font, rand, screen)
    scene.append(player_2)


    cardgroup = CardGroupManager(rand)
    scene.append(cardgroup)
    player_1.card_area.on_reordered.append(cardgroup.update_bonus_from_area)
    # opponent_area.on_reordered.append(cardgroup.update_bonus_from_area)
    return scene
