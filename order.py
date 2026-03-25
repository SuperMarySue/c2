import pygame
import random
from constants import *

class Order:
    def __init__(self, recipe_name, customer_type="normal"):
        self.recipe = RECIPES[recipe_name]
        self.recipe_name = recipe_name
        self.customer_type = customer_type
        self.customer = CUSTOMER_TYPES[customer_type]
        self.wait_time = self.customer["wait_time"]
        self.remaining_time = self.wait_time
        self.completed = False
        self.served = False
        
    def update(self):
        if not self.completed and not self.served:
            self.remaining_time -= 1/FPS
            if self.remaining_time <= 0:
                return False
        return True
        
    def complete(self):
        self.completed = True
        return self.recipe["price"] + self.customer["tip"]

class OrderSystem:
    def __init__(self):
        self.orders = []
        self.max_orders = 3
        self.spawn_timer = 0
        self.spawn_interval = 10
        
    def spawn_order(self):
        if len(self.orders) < self.max_orders:
            recipe_names = list(RECIPES.keys())
            recipe_name = random.choice(recipe_names)
            customer_type = "normal" if random.random() > 0.2 else "critic"
            order = Order(recipe_name, customer_type)
            self.orders.append(order)
            
    def update(self):
        self.spawn_timer += 1/FPS
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_order()
            self.spawn_timer = 0
            
        self.orders = [order for order in self.orders if order.update()]
        
    def serve_order(self, order_index):
        if 0 <= order_index < len(self.orders):
            order = self.orders[order_index]
            if not order.served:
                reward = order.complete()
                order.served = True
                self.orders.pop(order_index)
                return reward
        return 0
        
    def get_active_orders(self):
        return [order for order in self.orders if not order.served]
