

class StatBuff:
    attack:int = 0
    defense:int = 0
    range:int = 0
    speed:int = 0

    def __init__(self, attack=0, defense=0, range=0, speed=0) -> None:
        self.attack = attack
        self.defense = defense
        self.range = range
        self.speed = speed

    def __str__(self) -> str:
        out = []
        if self.attack > 0:
            out.append(f"+{self.attack} attack")
        if self.defense > 0:
            out.append(f"+{self.defense} defense")
        if self.range > 0:
            out.append(f"+{self.range} range")
        if self.speed > 0:
            out.append(f"+{self.speed} speed")
        return ",".join(out)


class SoldierData:
    weapon_type = 0
    suit = 0
    type_name:str = ""
    attack:int = 0
    defense:int = 0
    range:int = 1
    speed:int = 0
    max_health:int = 20
    health:int = 20
    status_effect:str = "" # WARNING: this type may change because im dumb
    buffs:list[StatBuff] = []

    def __init__(self, weapon_type, suit) -> None:
        stats = number_card_stats[weapon_type]
        self.weapon_type = weapon_type
        self.suit = suit
        # self.type_name = type_name
        self.attack = stats[0]
        self.defense = stats[2]
        self.range = stats[1]
        self.speed = stats[3]
        self.buffs = []

    def apply_buff(self, buff:StatBuff):
        self.buffs.append(buff)

    def get_attack(self) -> int:
        out = self.attack
        for buff in self.buffs:
            out += buff.attack
        return out

    def get_defense(self) -> int:
        out = self.defense
        for buff in self.buffs:
            out += buff.defense
        return out

    def get_range(self) -> int:
        out = self.range
        for buff in self.buffs:
            out += buff.range
        return out

    def get_speed(self) -> int:
        out = self.speed
        for buff in self.buffs:
            out += buff.speed
        return out


suit_color = [
    "#5b66b2", # Spades
    "#b2625b", # Hearts
    "#5bb265", # Clubs
    "#afb25b", # Diamonds
]

number_card_stats:list[tuple[int,int,int,int]] = [
    (3, 1, 2, 5),
    (3, 1, 3, 4),
    (4, 1, 2, 3),
    (4, 1, 3, 2),
    (3, 2, 4, 2),
    (3, 2, 2, 3),
    (2, 3, 1, 5),
    (2, 3, 2, 3),
    (2, 2, 3, 3),
    (1, 1, 3, 5)
]

modifier_buffs = [
    StatBuff(1, -1, 0, 0),
    StatBuff(1, 0, 0, -1),
    StatBuff(0, 1, -1, 0),
    StatBuff(-1, 0, 1, 0),
    StatBuff(0, 0, -1, 1)
]
