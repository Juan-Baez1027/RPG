import random

SKILLS = [
    # name, mp cost, dmg mult, level needed
    ("Power Strike", 5, 2, 1),
    ("Cleave", 10, 3, 3),
    ("Fireball", 15, 4, 5),
    ("Execute", 25, 6, 8),
]

ENEMY_LIST = [
    # name, hp, atk, df, xp
    ["Goblin", 18, 5, 1, 12],
    ["Wild Wolf", 22, 6, 1, 15],
    ["Bandit", 28, 7, 2, 20],
    ["Skeleton", 25, 6, 3, 18],
    ["Orc Brute", 40, 9, 3, 30],
    ["Dark Mage", 30, 10, 1, 28],
    ["Cave Troll", 55, 11, 4, 45],
]


class Player:
    def __init__(self, name):
        self.name = name
        self.lvl = 1
        self.xp = 0
        self.next_xp = 20
        self.hp = 50
        self.maxhp = 50
        self.mp = 20
        self.maxmp = 20
        self.atk = 8
        self.df = 3
        self.inv = {"Health Potion": 3, "Rusty Sword": 1, "Leather Armor": 1}
        self.weapon = None
        self.armor = None
        self.skills = []
        self.x = 0
        self.y = 0
        self.check_new_skills()

    def get_atk(self):
        bonus = 0
        if self.weapon:
            bonus += self.weapon[1]
        return self.atk + bonus

    def get_df(self):
        bonus = 0
        if self.armor:
            bonus += self.armor[1]
        return self.df + bonus

    def check_new_skills(self):
        for s in SKILLS:
            if s[3] <= self.lvl and s not in self.skills:
                self.skills.append(s)

    def gain_xp(self, amt):
        print(f"{self.name} gained {amt} xp")
        self.xp += amt
        # can level up more than once if its a big xp dump
        while self.xp >= self.next_xp:
            self.xp -= self.next_xp
            self.lvl += 1
            self.maxhp += 10
            self.hp = self.maxhp
            self.maxmp += 5
            self.mp = self.maxmp
            self.atk += 2
            self.df += 1
            self.next_xp = int(self.next_xp * 1.5)
            print(f"*** LEVEL UP! {self.name} is now level {self.lvl} ***")
            before = list(self.skills)
            self.check_new_skills()
            for sk in self.skills:
                if sk not in before:
                    print(f"  learned a new skill: {sk[0]}")

    def add_item(self, item, qty=1):
        if item in self.inv:
            self.inv[item] += qty
        else:
            self.inv[item] = qty

    def show_inventory(self):
        print("\n--- inventory ---")
        if self.weapon:
            print(f"weapon equipped: {self.weapon[0]} (+{self.weapon[1]} atk)")
        else:
            print("weapon equipped: none")
        if self.armor:
            print(f"armor equipped: {self.armor[0]} (+{self.armor[1]} df)")
        else:
            print("armor equipped: none")
        if not self.inv:
            print("(nothing in your bag)")
        for k, v in self.inv.items():
            print(f"  {k} x{v}")


def make_enemy(dlevel):
    base = random.choice(ENEMY_LIST)
    scale = 1 + (dlevel - 1) * 0.2
    name = base[0]
    hp = int(base[1] * scale)
    atk = int(base[2] * scale)
    df = base[3]
    xp = int(base[4] * scale)
    return {"name": name, "hp": hp, "maxhp": hp, "atk": atk, "df": df, "xp": xp}
