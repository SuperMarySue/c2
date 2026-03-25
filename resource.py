from constants import *

class ResourceSystem:
    def __init__(self):
        self.gold = STARTING_GOLD
        self.stamina = STARTING_STAMINA
        self.inventory = {
            "vegetable": 10,
            "meat": 5,
            "flour": 10
        }
        self.show_inventory = False
        self.daily_income = 0
        
    def add_gold(self, amount):
        self.gold += amount
        self.daily_income += amount
        
    def spend_gold(self, amount):
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False
        
    def drain_stamina(self, amount):
        self.stamina = max(0, self.stamina - amount)
        
    def regenerate_stamina(self):
        if self.stamina < MAX_STAMINA:
            self.stamina = min(MAX_STAMINA, self.stamina + STAMINA_REGEN / FPS)
            
    def use_ingredient(self, ingredient_type, amount=1):
        if self.inventory.get(ingredient_type, 0) >= amount:
            self.inventory[ingredient_type] -= amount
            return True
        return False
        
    def add_ingredient(self, ingredient_type, amount=1):
        if ingredient_type in self.inventory:
            self.inventory[ingredient_type] += amount
        else:
            self.inventory[ingredient_type] = amount
            
    def buy_ingredient(self, ingredient_type, amount=1):
        if ingredient_type in INGREDIENTS:
            cost = INGREDIENTS[ingredient_type]["price"] * amount
            if self.spend_gold(cost):
                self.add_ingredient(ingredient_type, amount)
                return True
        return False
        
    def update(self):
        self.regenerate_stamina()
