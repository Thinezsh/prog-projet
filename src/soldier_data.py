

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
    type_name:str = ""
    attack:int = 0
    defense:int = 0
    range:int = 1
    speed:int = 0
    max_health:int = 20
    health:int = 20
    status_effect:str = "" # WARNING: this type may change because im dumb

    def __init__(self, type_name, attack, defense, range, speed) -> None:
        self.type_name = type_name
        self.attack = attack
        self.defense = defense
        self.range = range
        self.speed = speed

    def apply_buff(self, buff:StatBuff):
        self.attack += buff.attack
        self.defense += buff.defense
        self.range += buff.range
        self.speed += buff.speed
