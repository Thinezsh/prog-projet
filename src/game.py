from random import Random
from time import time

from src.card import Card
from src.card_area import CardArea
from src.card_group_manager import CardGroupManager
from src.deck import Deck


def setup_game(scene, screen, font):
    player_area:CardArea = CardArea((1000, 64*3.5))
    player_area.x = 50
    player_area.y = (720-64*3.5)
    scene.append(player_area)

    opponent_area:CardArea = CardArea((1000, 64*3.5))
    opponent_area.x = 50
    opponent_area.y = -16
    opponent_area.can_be_interacted_with = False
    scene.append(opponent_area)

    rand = Random()
    rand.seed(time())

    deck:Deck = Deck(font)
    deck.player_hand = player_area
    deck.x = screen.get_width()*0.95 - Card.width
    deck.y = screen.get_height()*0.95 - Card.height
    scene.append(deck)
    deck.shuffle(rand)

    opp_deck:Deck = Deck(font)
    opp_deck.player_hand = opponent_area
    opp_deck.x = screen.get_width()*0.95 - Card.width
    opp_deck.y = 0
    scene.append(opp_deck)
    for card in opp_deck.children:
        card.flipped = True
    opp_deck.shuffle(rand)
    opp_deck.can_be_interacted_with = False

    cardgroup = CardGroupManager(rand)
    scene.append(cardgroup)
    player_area.on_reordered.append(cardgroup.update_bonus_from_area)
    # opponent_area.on_reordered.append(cardgroup.update_bonus_from_area)

    for _ in range(10):
        deck.transfer_top_card_to_area(player_area)
        opp_deck.transfer_top_card_to_area(opponent_area)
