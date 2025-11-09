class Armor:
    def __init__(self, name, defense, price):
        self.name = name
        self.defense = defense
        self.price = price

ARMORS = {
    "None": Armor("None", 0, 0),
    "Leather": Armor("Leather", 2, 50),
    "Chain": Armor("Chain", 4, 100),
    "Plate": Armor("Plate", 8, 200),
    "Dragon": Armor("Dragon", 12, 350)
}