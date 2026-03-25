import pygame
import random
import math
import os
import sys
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple

pygame.init()

def get_chinese_font(size):
    font_names = [
        "Microsoft YaHei",
        "SimHei",
        "SimSun",
        "NSimSun",
        "FangSong",
        "KaiTi",
        "Arial Unicode MS",
    ]
    for font_name in font_names:
        try:
            font = pygame.font.SysFont(font_name, size)
            test_surface = font.render("测试", True, (255, 255, 255))
            if test_surface.get_width() > 10:
                return font
        except:
            continue
    font_path = None
    possible_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    ]
    for path in possible_paths:
        if os.path.exists(path):
            font_path = path
            break
    if font_path:
        try:
            return pygame.font.Font(font_path, size)
        except:
            pass
    return pygame.font.Font(None, size)

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

COLORS = {
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'red': (220, 60, 60),
    'green': (60, 180, 60),
    'blue': (60, 120, 200),
    'yellow': (240, 200, 60),
    'orange': (240, 140, 40),
    'brown': (139, 90, 43),
    'gray': (128, 128, 128),
    'light_gray': (200, 200, 200),
    'dark_gray': (80, 80, 80),
    'pink': (255, 182, 193),
    'purple': (147, 112, 219),
    'cyan': (0, 200, 200),
    'gold': (255, 215, 0),
    'dark_green': (34, 139, 34),
    'cream': (255, 253, 208),
    'wood': (160, 120, 80),
    'tile': (220, 220, 200),
}

class GameState(Enum):
    MAIN_MENU = "main_menu"
    PLAYING = "playing"
    PAUSED = "paused"
    DAY_END = "day_end"
    UPGRADE = "upgrade"
    GAME_WIN = "game_win"

class IngredientType(Enum):
    VEGETABLE = "蔬菜"
    MEAT = "肉类"
    FLOUR = "面粉"
    TOMATO = "番茄"
    LETTUCE = "生菜"
    BEEF = "牛肉"
    CHICKEN = "鸡肉"
    FISH = "鱼肉"

@dataclass
class Ingredient:
    type: IngredientType
    name: str
    color: Tuple[int, int, int]
    cook_time: float = 0
    is_cooked: bool = False
    is_burned: bool = False

@dataclass
class Dish:
    name: str
    ingredients: List[Ingredient]
    quality: float = 1.0

@dataclass
class Recipe:
    name: str
    required_ingredients: List[IngredientType]
    cook_time: float
    price: int
    difficulty: int = 1

RECIPES = {
    "蔬菜沙拉": Recipe("蔬菜沙拉", [IngredientType.VEGETABLE], 3.0, 30),
    "牛排": Recipe("牛排", [IngredientType.BEEF], 8.0, 80, 2),
    "鸡肉饭": Recipe("鸡肉饭", [IngredientType.CHICKEN], 6.0, 50),
    "烤鱼": Recipe("烤鱼", [IngredientType.FISH], 5.0, 60, 2),
    "汉堡": Recipe("汉堡", [IngredientType.MEAT], 7.0, 70, 3),
}

INGREDIENT_TO_DISH = {
    IngredientType.VEGETABLE: "蔬菜沙拉",
    IngredientType.MEAT: "汉堡",
    IngredientType.FLOUR: "汉堡",
    IngredientType.TOMATO: "蔬菜沙拉",
    IngredientType.LETTUCE: "蔬菜沙拉",
    IngredientType.BEEF: "牛排",
    IngredientType.CHICKEN: "鸡肉饭",
    IngredientType.FISH: "烤鱼",
}

class CustomerType(Enum):
    NORMAL = "normal"
    CRITIC = "critic"

@dataclass
class Customer:
    x: float
    y: float
    order: Optional[str]
    patience: float
    max_patience: float
    customer_type: CustomerType
    state: str = "waiting"
    satisfaction: float = 1.0
    wait_time: float = 0

class Chef:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 50
        self.speed = 200
        self.stamina = 100
        self.max_stamina = 100
        self.holding: Optional[Ingredient] = None
        self.holding_dish: Optional[Dish] = None
        self.speed_boost = False
        self.boost_timer = 0
        self.facing = "down"
        
    def update(self, dt: float, keys, walls: List[pygame.Rect]):
        dx, dy = 0, 0
        current_speed = self.speed
        
        if self.speed_boost:
            current_speed = self.speed * 1.8
            self.boost_timer -= dt
            self.stamina -= dt * 15
            if self.boost_timer <= 0 or self.stamina <= 0:
                self.speed_boost = False
        
        if keys[pygame.K_w]:
            dy = -current_speed * dt
            self.facing = "up"
        if keys[pygame.K_s]:
            dy = current_speed * dt
            self.facing = "down"
        if keys[pygame.K_a]:
            dx = -current_speed * dt
            self.facing = "left"
        if keys[pygame.K_d]:
            dx = current_speed * dt
            self.facing = "right"
        
        new_rect = pygame.Rect(self.x + dx, self.y, self.width, self.height)
        can_move_x = True
        for wall in walls:
            if new_rect.colliderect(wall):
                can_move_x = False
                break
        if can_move_x:
            self.x += dx
        
        new_rect = pygame.Rect(self.x, self.y + dy, self.width, self.height)
        can_move_y = True
        for wall in walls:
            if new_rect.colliderect(wall):
                can_move_y = False
                break
        if can_move_y:
            self.y += dy
        
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        self.y = max(0, min(SCREEN_HEIGHT - self.height, self.y))
        
        if not self.speed_boost and self.stamina < self.max_stamina:
            self.stamina = min(self.max_stamina, self.stamina + dt * 5)
    
    def activate_boost(self):
        if self.stamina > 20 and not self.speed_boost:
            self.speed_boost = True
            self.boost_timer = 3.0
    
    def draw(self, screen):
        color = COLORS['white'] if not self.speed_boost else COLORS['cyan']
        pygame.draw.rect(screen, color, (self.x, self.y, self.width, self.height), border_radius=5)
        pygame.draw.rect(screen, COLORS['black'], (self.x, self.y, self.width, self.height), 2, border_radius=5)
        
        head_y = self.y - 15
        pygame.draw.circle(screen, COLORS['pink'], (int(self.x + self.width//2), int(head_y + 10)), 12)
        pygame.draw.circle(screen, COLORS['black'], (int(self.x + self.width//2), int(head_y + 10)), 12, 2)
        
        hat_points = [
            (self.x + self.width//2 - 15, head_y + 5),
            (self.x + self.width//2, head_y - 15),
            (self.x + self.width//2 + 15, head_y + 5),
        ]
        pygame.draw.polygon(screen, COLORS['white'], hat_points)
        pygame.draw.polygon(screen, COLORS['black'], hat_points, 2)
        
        if self.holding:
            ing_color = self.holding.color
            pygame.draw.circle(screen, ing_color, (int(self.x + self.width//2), int(self.y - 5)), 8)
            pygame.draw.circle(screen, COLORS['black'], (int(self.x + self.width//2), int(self.y - 5)), 8, 1)
        
        if self.holding_dish:
            pygame.draw.rect(screen, COLORS['gold'], (self.x + self.width//2 - 12, self.y - 20, 24, 18), border_radius=3)
            pygame.draw.rect(screen, COLORS['black'], (self.x + self.width//2 - 12, self.y - 20, 24, 18), 1, border_radius=3)

class KitchenObject:
    def __init__(self, x: float, y: float, width: float, height: float, obj_type: str):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.obj_type = obj_type
        self.rect = pygame.Rect(x, y, width, height)
        self.content: Optional[Ingredient] = None
        self.dish: Optional[Dish] = None
        self.cooking = False
        self.cook_timer = 0
        self.required_cook_time = 0
        
    def draw(self, screen):
        if self.obj_type == "fridge":
            pygame.draw.rect(screen, COLORS['blue'], self.rect, border_radius=5)
            pygame.draw.rect(screen, COLORS['light_gray'], (self.x + 5, self.y + 5, self.width - 10, self.height//3), border_radius=3)
            pygame.draw.rect(screen, COLORS['black'], self.rect, 2, border_radius=5)
            font = get_chinese_font(18)
            text = font.render("冰箱", True, COLORS['white'])
            screen.blit(text, (self.x + self.width//2 - text.get_width()//2, self.y + self.height - 25))
            
        elif self.obj_type == "stove":
            color = COLORS['orange'] if self.cooking else COLORS['gray']
            pygame.draw.rect(screen, color, self.rect, border_radius=3)
            pygame.draw.rect(screen, COLORS['dark_gray'], self.rect, 2, border_radius=3)
            
            for i in range(2):
                for j in range(2):
                    burner_x = self.x + 15 + i * 40
                    burner_y = self.y + 15 + j * 40
                    burner_color = COLORS['red'] if self.cooking else COLORS['dark_gray']
                    pygame.draw.circle(screen, burner_color, (int(burner_x), int(burner_y)), 12)
                    pygame.draw.circle(screen, COLORS['black'], (int(burner_x), int(burner_y)), 12, 1)
            
            if self.content:
                pygame.draw.rect(screen, COLORS['dark_gray'], (self.x + 5, self.y - 15, self.width - 10, 15), border_radius=2)
                if self.cooking:
                    progress = min(1.0, self.cook_timer / self.required_cook_time) if self.required_cook_time > 0 else 0
                    bar_width = (self.width - 14) * progress
                    bar_color = COLORS['green'] if progress < 0.9 else COLORS['red']
                    pygame.draw.rect(screen, bar_color, (self.x + 7, self.y - 13, bar_width, 11), border_radius=2)
            
            if self.dish:
                pygame.draw.rect(screen, COLORS['gold'], (self.x + 10, self.y + 20, 60, 30), border_radius=3)
                pygame.draw.rect(screen, COLORS['black'], (self.x + 10, self.y + 20, 60, 30), 1, border_radius=3)
                font = get_chinese_font(14)
                text = font.render(self.dish.name, True, COLORS['black'])
                screen.blit(text, (self.x + 40 - text.get_width()//2, self.y + 28))
                    
        elif self.obj_type == "counter":
            pygame.draw.rect(screen, COLORS['wood'], self.rect, border_radius=3)
            pygame.draw.rect(screen, COLORS['brown'], self.rect, 2, border_radius=3)
            
        elif self.obj_type == "serving":
            pygame.draw.rect(screen, COLORS['green'], self.rect, border_radius=5)
            pygame.draw.rect(screen, COLORS['dark_green'], self.rect, 2, border_radius=5)
            font = get_chinese_font(18)
            text = font.render("上菜区", True, COLORS['white'])
            screen.blit(text, (self.x + self.width//2 - text.get_width()//2, self.y + self.height//2 - 10))
            
        elif self.obj_type == "table":
            pygame.draw.rect(screen, COLORS['brown'], self.rect, border_radius=3)
            pygame.draw.rect(screen, COLORS['dark_gray'], self.rect, 2, border_radius=3)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("米其林厨房 - 厨师之路")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.MAIN_MENU
        self.font = get_chinese_font(36)
        self.small_font = get_chinese_font(24)
        self.large_font = get_chinese_font(72)
        
        self.gold = 500
        self.total_gold = 0
        self.day = 1
        self.stars = 0
        self.unlocked_recipes = ["蔬菜沙拉"]
        
        self.chef = Chef(400, 400)
        self.kitchen_objects: List[KitchenObject] = []
        self.walls: List[pygame.Rect] = []
        self.customers: List[Customer] = []
        self.orders: List[Dict] = []
        self.completed_dishes: List[Tuple[str, float]] = []
        
        self.inventory: Dict[IngredientType, int] = {
            IngredientType.VEGETABLE: 10,
            IngredientType.MEAT: 10,
            IngredientType.FLOUR: 10,
            IngredientType.TOMATO: 8,
            IngredientType.LETTUCE: 8,
            IngredientType.BEEF: 5,
            IngredientType.CHICKEN: 5,
            IngredientType.FISH: 3,
        }
        
        self.fridge_level = 1
        self.stove_level = 1
        self.customer_spawn_timer = 0
        self.day_timer = 180
        self.day_income = 0
        
        self.fade_alpha = 0
        self.fading = False
        self.fade_target = None
        
        self.setup_kitchen()
        
    def setup_kitchen(self):
        self.kitchen_objects = []
        self.walls = []
        
        fridge = KitchenObject(50, 100, 80, 120, "fridge")
        self.kitchen_objects.append(fridge)
        
        for i in range(self.stove_level):
            stove = KitchenObject(200 + i * 100, 100, 80, 100, "stove")
            self.kitchen_objects.append(stove)
        
        counter1 = KitchenObject(50, 300, 100, 60, "counter")
        counter2 = KitchenObject(50, 400, 100, 60, "counter")
        self.kitchen_objects.extend([counter1, counter2])
        
        serving = KitchenObject(SCREEN_WIDTH - 150, 300, 120, 150, "serving")
        self.kitchen_objects.append(serving)
        
        for i in range(4):
            table = KitchenObject(400 + i * 150, 500, 80, 60, "table")
            self.kitchen_objects.append(table)
        
        for obj in self.kitchen_objects:
            self.walls.append(obj.rect)
        
        border_walls = [
            pygame.Rect(0, 0, SCREEN_WIDTH, 10),
            pygame.Rect(0, SCREEN_HEIGHT - 10, SCREEN_WIDTH, 10),
            pygame.Rect(0, 0, 10, SCREEN_HEIGHT),
            pygame.Rect(SCREEN_WIDTH - 10, 0, 10, SCREEN_HEIGHT),
        ]
        self.walls.extend(border_walls)
        
    def spawn_customer(self):
        if len(self.customers) < 4 + self.stars:
            available_recipes = [r for r in self.unlocked_recipes]
            if available_recipes:
                order = random.choice(available_recipes)
                customer_type = CustomerType.CRITIC if random.random() < 0.15 else CustomerType.NORMAL
                patience = 60 if customer_type == CustomerType.NORMAL else 45
                
                table_x = 400 + len(self.customers) * 150
                customer = Customer(
                    x=table_x,
                    y=450,
                    order=order,
                    patience=patience,
                    max_patience=patience,
                    customer_type=customer_type
                )
                self.customers.append(customer)
                
                self.orders.append({
                    'recipe': order,
                    'customer_idx': len(self.customers) - 1,
                    'time_remaining': patience,
                    'bonus': 1.5 if customer_type == CustomerType.CRITIC else 1.0
                })
    
    def handle_interaction(self):
        chef_rect = pygame.Rect(self.chef.x - 10, self.chef.y - 10, 
                                self.chef.width + 20, self.chef.height + 20)
        
        for obj in self.kitchen_objects:
            if chef_rect.colliderect(obj.rect):
                if obj.obj_type == "fridge":
                    return self.interact_fridge(obj)
                elif obj.obj_type == "stove":
                    return self.interact_stove(obj)
                elif obj.obj_type == "counter":
                    return self.interact_counter(obj)
                elif obj.obj_type == "serving":
                    return self.interact_serving(obj)
        return False
    
    def interact_fridge(self, obj: KitchenObject):
        if self.chef.holding is None and self.chef.holding_dish is None:
            ingredients = list(self.inventory.keys())
            available = [i for i in ingredients if self.inventory[i] > 0]
            if available:
                selected = random.choice(available)
                self.inventory[selected] -= 1
                colors = {
                    IngredientType.VEGETABLE: COLORS['green'],
                    IngredientType.MEAT: COLORS['red'],
                    IngredientType.FLOUR: COLORS['cream'],
                    IngredientType.TOMATO: COLORS['red'],
                    IngredientType.LETTUCE: COLORS['green'],
                    IngredientType.BEEF: COLORS['brown'],
                    IngredientType.CHICKEN: COLORS['orange'],
                    IngredientType.FISH: COLORS['cyan'],
                }
                self.chef.holding = Ingredient(selected, selected.value, colors.get(selected, COLORS['white']))
                return True
        return False
    
    def interact_stove(self, obj: KitchenObject):
        if self.chef.holding and not obj.content and not obj.dish:
            obj.content = self.chef.holding
            obj.cooking = True
            obj.cook_timer = 0
            recipe = RECIPES.get(INGREDIENT_TO_DISH.get(self.chef.holding.type, "蔬菜沙拉"))
            obj.required_cook_time = recipe.cook_time if recipe else 5.0
            self.chef.holding = None
            return True
        elif obj.dish and not self.chef.holding and not self.chef.holding_dish:
            self.chef.holding_dish = obj.dish
            obj.dish = None
            obj.cooking = False
            return True
        elif obj.content and not obj.content.is_cooked and not self.chef.holding and not self.chef.holding_dish:
            pass
        elif obj.content and obj.content.is_burned:
            obj.content = None
            obj.cooking = False
            return True
        return False
    
    def interact_counter(self, obj: KitchenObject):
        if self.chef.holding and not obj.content:
            obj.content = self.chef.holding
            self.chef.holding = None
            return True
        elif obj.content and not self.chef.holding and not self.chef.holding_dish:
            self.chef.holding = obj.content
            obj.content = None
            return True
        return False
    
    def interact_serving(self, obj: KitchenObject):
        if self.chef.holding_dish:
            dish_name = self.chef.holding_dish.name
            for order in self.orders[:]:
                if order['customer_idx'] < len(self.customers):
                    customer = self.customers[order['customer_idx']]
                    if order['recipe'] == dish_name:
                        recipe = RECIPES.get(dish_name)
                        if recipe:
                            price = int(recipe.price * order['bonus'] * customer.satisfaction * self.chef.holding_dish.quality)
                            self.gold += price
                            self.day_income += price
                            self.total_gold += price
                            self.completed_dishes.append((dish_name, customer.satisfaction))
                            
                            self.customers.remove(customer)
                            self.orders.remove(order)
                            
                            for o in self.orders:
                                if o['customer_idx'] > order['customer_idx']:
                                    o['customer_idx'] -= 1
                            
                            self.chef.holding_dish = None
                            return True
            self.chef.holding_dish = None
            return True
        return False
    
    def update_cooking(self, dt: float):
        for obj in self.kitchen_objects:
            if obj.obj_type == "stove" and obj.cooking and obj.content:
                obj.cook_timer += dt
                if obj.cook_timer >= obj.required_cook_time and not obj.content.is_cooked:
                    obj.content.is_cooked = True
                    dish_name = INGREDIENT_TO_DISH.get(obj.content.type, "蔬菜沙拉")
                    quality = 1.0
                    if obj.cook_timer <= obj.required_cook_time * 1.1:
                        quality = 1.5
                    obj.dish = Dish(dish_name, [obj.content], quality)
                    obj.content = None
                if obj.content and obj.cook_timer >= obj.required_cook_time * 1.5:
                    obj.content.is_burned = True
    
    def update_customers(self, dt: float):
        for customer in self.customers[:]:
            customer.wait_time += dt
            customer.patience -= dt
            customer.satisfaction = max(0.5, customer.patience / customer.max_patience)
            
            if customer.patience <= 0:
                self.customers.remove(customer)
                for order in self.orders[:]:
                    if order['customer_idx'] < len(self.customers) + 1:
                        if self.customers and self.customers[-1] == customer:
                            self.orders.remove(order)
                            break
                
                for order in self.orders:
                    idx = self.customers.index(customer) if customer in self.customers else -1
                    if order['customer_idx'] > idx and idx >= 0:
                        order['customer_idx'] -= 1
    
    def update_orders(self, dt: float):
        for order in self.orders:
            order['time_remaining'] -= dt
    
    def check_win_condition(self):
        if self.total_gold >= 50000 and len(self.unlocked_recipes) >= 3 and self.stars >= 1:
            return True
        return False
    
    def draw_main_menu(self):
        self.screen.fill(COLORS['dark_gray'])
        
        title = self.large_font.render("米其林厨房", True, COLORS['gold'])
        subtitle = self.font.render("厨师之路", True, COLORS['white'])
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 200))
        self.screen.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 280))
        
        start_text = self.font.render("按 SPACE 开始游戏", True, COLORS['white'])
        self.screen.blit(start_text, (SCREEN_WIDTH//2 - start_text.get_width()//2, 400))
        
        controls = [
            "WASD - 移动",
            "鼠标左键 - 拿/放食材、使用厨具",
            "空格 - 主厨特技（加速）",
            "E - 与设施交互"
        ]
        for i, ctrl in enumerate(controls):
            text = self.small_font.render(ctrl, True, COLORS['light_gray'])
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 480 + i * 30))
    
    def draw_playing(self):
        self.screen.fill(COLORS['tile'])
        
        for obj in self.kitchen_objects:
            obj.draw(self.screen)
        
        for customer in self.customers:
            color = COLORS['purple'] if customer.customer_type == CustomerType.CRITIC else COLORS['blue']
            pygame.draw.ellipse(self.screen, color, (customer.x, customer.y, 40, 50))
            pygame.draw.ellipse(self.screen, COLORS['black'], (customer.x, customer.y, 40, 50), 2)
            
            pygame.draw.circle(self.screen, COLORS['pink'], (int(customer.x + 20), int(customer.y - 5)), 10)
            pygame.draw.circle(self.screen, COLORS['black'], (int(customer.x + 20), int(customer.y - 5)), 10, 1)
            
            if customer.order:
                order_text = self.small_font.render(customer.order, True, COLORS['black'])
                self.screen.blit(order_text, (customer.x - order_text.get_width()//2 + 20, customer.y - 30))
            
            patience_ratio = customer.patience / customer.max_patience
            bar_color = COLORS['green'] if patience_ratio > 0.5 else COLORS['yellow'] if patience_ratio > 0.25 else COLORS['red']
            pygame.draw.rect(self.screen, COLORS['dark_gray'], (customer.x - 5, customer.y - 45, 50, 8))
            pygame.draw.rect(self.screen, bar_color, (customer.x - 5, customer.y - 45, 50 * patience_ratio, 8))
        
        self.chef.draw(self.screen)
        
        self.draw_ui()
    
    def draw_ui(self):
        pygame.draw.rect(self.screen, COLORS['gold'], (SCREEN_WIDTH//2 - 80, 10, 160, 40), border_radius=5)
        gold_text = self.font.render(f"${self.gold}", True, COLORS['black'])
        self.screen.blit(gold_text, (SCREEN_WIDTH//2 - gold_text.get_width()//2, 18))
        
        pygame.draw.rect(self.screen, COLORS['dark_gray'], (10, 10, 200, 25), border_radius=3)
        stamina_ratio = self.chef.stamina / self.chef.max_stamina
        bar_color = COLORS['cyan'] if self.chef.speed_boost else COLORS['green']
        pygame.draw.rect(self.screen, bar_color, (12, 12, 196 * stamina_ratio, 21), border_radius=3)
        stamina_text = self.small_font.render("体力", True, COLORS['white'])
        self.screen.blit(stamina_text, (15, 14))
        
        pygame.draw.rect(self.screen, COLORS['dark_gray'], (SCREEN_WIDTH - 220, 10, 210, 30 + len(self.orders) * 25), border_radius=5)
        orders_title = self.small_font.render("当前订单:", True, COLORS['white'])
        self.screen.blit(orders_title, (SCREEN_WIDTH - 210, 15))
        
        for i, order in enumerate(self.orders[:5]):
            recipe = RECIPES.get(order['recipe'])
            if recipe:
                time_color = COLORS['green'] if order['time_remaining'] > 30 else COLORS['yellow'] if order['time_remaining'] > 15 else COLORS['red']
                order_text = self.small_font.render(f"{order['recipe']} - {int(order['time_remaining'])}s", True, time_color)
                self.screen.blit(order_text, (SCREEN_WIDTH - 210, 40 + i * 25))
        
        pygame.draw.rect(self.screen, COLORS['dark_gray'], (10, SCREEN_HEIGHT - 60, 400, 50), border_radius=5)
        inv_title = self.small_font.render("库存:", True, COLORS['white'])
        self.screen.blit(inv_title, (20, SCREEN_HEIGHT - 55))
        
        x_offset = 70
        for ing_type, count in self.inventory.items():
            if count > 0:
                inv_text = self.small_font.render(f"{ing_type.value}:{count}", True, COLORS['white'])
                self.screen.blit(inv_text, (x_offset, SCREEN_HEIGHT - 55))
                x_offset += 80
        
        day_text = self.small_font.render(f"第 {self.day} 天 | 剩余: {int(self.day_timer)}s | 今日收入: ${self.day_income}", True, COLORS['black'])
        self.screen.blit(day_text, (SCREEN_WIDTH//2 - day_text.get_width()//2, 60))
        
        if self.chef.holding:
            hold_text = self.small_font.render(f"手持: {self.chef.holding.name}", True, COLORS['black'])
            self.screen.blit(hold_text, (self.chef.x - hold_text.get_width()//2 + 20, self.chef.y - 40))
        
        if self.chef.holding_dish:
            quality_text = "完美" if self.chef.holding_dish.quality > 1.0 else "普通"
            hold_text = self.small_font.render(f"菜品: {self.chef.holding_dish.name} ({quality_text})", True, COLORS['gold'])
            self.screen.blit(hold_text, (self.chef.x - hold_text.get_width()//2 + 20, self.chef.y - 50))
    
    def draw_paused(self):
        self.draw_playing()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(COLORS['black'])
        overlay.set_alpha(150)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.large_font.render("暂停", True, COLORS['white'])
        self.screen.blit(pause_text, (SCREEN_WIDTH//2 - pause_text.get_width()//2, 300))
        
        resume_text = self.font.render("按 ESC 继续 | 按 Q 退出", True, COLORS['white'])
        self.screen.blit(resume_text, (SCREEN_WIDTH//2 - resume_text.get_width()//2, 400))
    
    def draw_day_end(self):
        self.screen.fill(COLORS['dark_gray'])
        
        title = self.large_font.render(f"第 {self.day} 天结束", True, COLORS['gold'])
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        stats = [
            f"今日收入: ${self.day_income}",
            f"总金币: ${self.total_gold}",
            f"完成菜品: {len(self.completed_dishes)} 道",
            f"星级: {'★' * self.stars}{'☆' * (3 - self.stars)}"
        ]
        
        for i, stat in enumerate(stats):
            text = self.font.render(stat, True, COLORS['white'])
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 250 + i * 50))
        
        next_text = self.font.render("按 SPACE 进入下一天 | 按 U 升级设备", True, COLORS['white'])
        self.screen.blit(next_text, (SCREEN_WIDTH//2 - next_text.get_width()//2, 500))
    
    def draw_upgrade(self):
        self.screen.fill(COLORS['dark_gray'])
        
        title = self.large_font.render("设备升级", True, COLORS['gold'])
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        gold_text = self.font.render(f"当前金币: ${self.gold}", True, COLORS['white'])
        self.screen.blit(gold_text, (SCREEN_WIDTH//2 - gold_text.get_width()//2, 180))
        
        upgrades = [
            (f"炉灶升级 (当前: {self.stove_level}级)", 500 * self.stove_level, "stove"),
            (f"冰箱升级 (当前: {self.fridge_level}级)", 300 * self.fridge_level, "fridge"),
            ("解锁菜谱: 牛排", 1000, "recipe_steak"),
            ("解锁菜谱: 鸡肉饭", 800, "recipe_chicken"),
            ("解锁菜谱: 烤鱼", 1200, "recipe_fish"),
            ("解锁菜谱: 汉堡", 1500, "recipe_burger"),
        ]
        
        for i, (name, cost, upgrade_type) in enumerate(upgrades):
            y = 250 + i * 60
            can_afford = self.gold >= cost
            
            rect = pygame.Rect(SCREEN_WIDTH//2 - 200, y, 400, 50)
            color = COLORS['green'] if can_afford else COLORS['gray']
            pygame.draw.rect(self.screen, color, rect, border_radius=5)
            pygame.draw.rect(self.screen, COLORS['white'], rect, 2, border_radius=5)
            
            text = self.font.render(f"{name} - ${cost}", True, COLORS['white'])
            self.screen.blit(text, (rect.x + 20, rect.y + 12))
            
            key_text = self.small_font.render(f"按 {i+1}", True, COLORS['yellow'])
            self.screen.blit(key_text, (rect.x + 350, rect.y + 15))
        
        back_text = self.font.render("按 ESC 返回", True, COLORS['white'])
        self.screen.blit(back_text, (SCREEN_WIDTH//2 - back_text.get_width()//2, 650))
    
    def draw_game_win(self):
        self.screen.fill(COLORS['black'])
        
        title = self.large_font.render("恭喜获得米其林一星!", True, COLORS['gold'])
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 250))
        
        stats = [
            f"总金币: ${self.total_gold}",
            f"游戏天数: {self.day} 天",
            f"解锁菜谱: {len(self.unlocked_recipes)} 个",
        ]
        
        for i, stat in enumerate(stats):
            text = self.font.render(stat, True, COLORS['white'])
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 350 + i * 50))
        
        restart_text = self.font.render("按 R 重新开始 | 按 Q 退出", True, COLORS['white'])
        self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 550))
    
    def draw_fade(self):
        if self.fading:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill(COLORS['black'])
            overlay.set_alpha(self.fade_alpha)
            self.screen.blit(overlay, (0, 0))
    
    def handle_upgrade(self, key):
        upgrades = [
            ("stove", 500 * self.stove_level),
            ("fridge", 300 * self.fridge_level),
            ("recipe_steak", 1000),
            ("recipe_chicken", 800),
            ("recipe_fish", 1200),
            ("recipe_burger", 1500),
        ]
        
        idx = key - pygame.K_1
        if 0 <= idx < len(upgrades):
            upgrade_type, cost = upgrades[idx]
            if self.gold >= cost:
                self.gold -= cost
                
                if upgrade_type == "stove":
                    self.stove_level += 1
                    self.setup_kitchen()
                elif upgrade_type == "fridge":
                    self.fridge_level += 1
                    for ing in self.inventory:
                        self.inventory[ing] += 5
                elif upgrade_type == "recipe_steak" and "牛排" not in self.unlocked_recipes:
                    self.unlocked_recipes.append("牛排")
                elif upgrade_type == "recipe_chicken" and "鸡肉饭" not in self.unlocked_recipes:
                    self.unlocked_recipes.append("鸡肉饭")
                elif upgrade_type == "recipe_fish" and "烤鱼" not in self.unlocked_recipes:
                    self.unlocked_recipes.append("烤鱼")
                elif upgrade_type == "recipe_burger" and "汉堡" not in self.unlocked_recipes:
                    self.unlocked_recipes.append("汉堡")
                
                if len(self.unlocked_recipes) >= 3 and self.total_gold >= 50000:
                    self.stars = max(1, self.stars)
    
    def start_new_day(self):
        self.day += 1
        self.day_timer = 180
        self.day_income = 0
        self.completed_dishes = []
        self.customers = []
        self.orders = []
        self.customer_spawn_timer = 0
        
        for ing in self.inventory:
            self.inventory[ing] = min(self.inventory[ing] + 3, 20 + self.fridge_level * 5)
        
        self.chef.stamina = self.chef.max_stamina
        self.chef.x = 400
        self.chef.y = 400
        self.chef.holding = None
        self.chef.holding_dish = None
        
        for obj in self.kitchen_objects:
            obj.content = None
            obj.dish = None
            obj.cooking = False
        
        self.state = GameState.PLAYING
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    
                elif event.type == pygame.KEYDOWN:
                    if self.state == GameState.MAIN_MENU:
                        if event.key == pygame.K_SPACE:
                            self.state = GameState.PLAYING
                            
                    elif self.state == GameState.PLAYING:
                        if event.key == pygame.K_ESCAPE:
                            self.state = GameState.PAUSED
                        elif event.key == pygame.K_SPACE:
                            self.chef.activate_boost()
                        elif event.key == pygame.K_e:
                            self.handle_interaction()
                            
                    elif self.state == GameState.PAUSED:
                        if event.key == pygame.K_ESCAPE:
                            self.state = GameState.PLAYING
                        elif event.key == pygame.K_q:
                            self.running = False
                            
                    elif self.state == GameState.DAY_END:
                        if event.key == pygame.K_SPACE:
                            self.start_new_day()
                        elif event.key == pygame.K_u:
                            self.state = GameState.UPGRADE
                            
                    elif self.state == GameState.UPGRADE:
                        if event.key == pygame.K_ESCAPE:
                            self.state = GameState.DAY_END
                        elif pygame.K_1 <= event.key <= pygame.K_6:
                            self.handle_upgrade(event.key)
                            
                    elif self.state == GameState.GAME_WIN:
                        if event.key == pygame.K_r:
                            self.__init__()
                        elif event.key == pygame.K_q:
                            self.running = False
                            
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and self.state == GameState.PLAYING:
                        self.handle_interaction()
            
            if self.state == GameState.PLAYING:
                keys = pygame.key.get_pressed()
                self.chef.update(dt, keys, self.walls)
                
                self.day_timer -= dt
                if self.day_timer <= 0:
                    self.state = GameState.DAY_END
                    if self.day_income >= 500:
                        self.stars = min(3, self.stars + 1)
                
                self.customer_spawn_timer -= dt
                if self.customer_spawn_timer <= 0:
                    self.spawn_customer()
                    self.customer_spawn_timer = random.uniform(15, 30)
                
                self.update_cooking(dt)
                self.update_customers(dt)
                self.update_orders(dt)
                
                if self.check_win_condition():
                    self.state = GameState.GAME_WIN
            
            if self.state == GameState.MAIN_MENU:
                self.draw_main_menu()
            elif self.state == GameState.PLAYING:
                self.draw_playing()
            elif self.state == GameState.PAUSED:
                self.draw_paused()
            elif self.state == GameState.DAY_END:
                self.draw_day_end()
            elif self.state == GameState.UPGRADE:
                self.draw_upgrade()
            elif self.state == GameState.GAME_WIN:
                self.draw_game_win()
            
            self.draw_fade()
            pygame.display.flip()
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
