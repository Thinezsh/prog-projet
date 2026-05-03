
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

class SoldierData:
    '''represents a soldier, a character to summon onto the field from your hand'''
    weapon_stats:list[tuple[int,int,int,int]] = [
        (3, 1, 2, 5),   #WEAPON_KNUCKLE = 0
        (3, 1, 3, 4),   #WEAPON_CLUB = 1
        (4, 1, 2, 3),   #WEAPON_DAGGER = 2
        (4, 1, 3, 2),   #WEAPON_AXE = 3
        (3, 2, 4, 2),   #WEAPON_LANCE = 4
        (3, 2, 2, 3),   #WEAPON_CHAINS = 5
        (2, 3, 1, 5),   #WEAPON_SLINGSHOT = 6
        (2, 3, 2, 3),   #WEAPON_BOW = 7
        (2, 2, 3, 3),   #WEAPON_FIRE = 8
        (1, 1, 3, 5),   #WEAPON_MEDIC = 10
        (1, 1, 1, 1)    #WEAPON_MAIN = 11
    ]

    STATUS_NONE = 0
    STATUS_FIRE = 1
    STATUS_BLEED = 2
    STATUS_CHAINED = 3
    STATUS_STRUCK = 4
    STATUS_HEALED = 5    
    
    def __init__(self, weapon_type:int):
        self.weapon_type = weapon_type
        stats = SoldierData.weapon_stats[weapon_type]

        self.health = 20
        self.status = SoldierData.STATUS_NONE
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