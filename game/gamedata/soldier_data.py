
class StatBuff:
    '''represents a buff given to a matching group of cards'''

    def __init__(self, attack:int, defense:int, range:int, speed:int) -> None:
        self.attack = attack
        self.defense = defense
        self.range = range
        self.speed = speed
    
    def __str__(self) -> str:
        output:list[str] = []
        if self.attack > 0:
            output.append(f"+{self.attack} attack")
        if self.defense > 0:
            output.append(f"+{self.defense} defense")
        if self.range > 0:
            output.append(f"+{self.range} range")
        if self.speed > 0:
            output.append(f"+{self.speed} speed")
        return ",".join(output)

class Soldier:
    '''represents a soldier, a character to summon onto the field from your hand'''
    weapon_stats:list[tuple[int,int,int,int]] = [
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

    STATUS_NONE = 0
    STATUS_FIRE = 1
    STATUS_BLEED = 2
    STATUS_CHAINED = 3
    STATUS_STRUCK = 4
    STATUS_HEALED = 5    
    
    def __init__(self, weapon_type:int):
        self.weapon_type = weapon_type
        stats = Soldier.weapon_stats[weapon_type]

        self.health = 20
        self.status = Soldier.STATUS_NONE
        self.attack, self.defense, self.range, self.speed = stats
        self.buffs:list[StatBuff] = []
    
    def apply_buff(self, buff:StatBuff) -> None:
        self.buffs.append(buff)
        return None
    
    def __getattribute__(self, stat):
        '''get stats'''
        output = 0
        match stat:
            case 'attack':
                output = self.attack
                output += sum([buff.attack for buff in self.buffs])
            case 'defense':
                output = self.attack
                output += sum([buff.defense for buff in self.buffs])
            case 'range':
                output = self.attack
                output += sum([buff.range for buff in self.buffs])
            case 'speed':
                output = self.attack
                output += sum([buff.speed for buff in self.buffs])
            case _:
                pass
        return output