import pygame
import os
from constants import *

class Facility:
    _chinese_font = None
    
    @staticmethod
    def init_font():
        if Facility._chinese_font is None:
            font_paths = [
                "C:/Windows/Fonts/simsun.ttc",
                "C:/Windows/Fonts/msyh.ttc",
                "C:/Windows/Fonts/simhei.ttf",
            ]
            
            selected_font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    selected_font = font_path
                    break
            
            try:
                if selected_font:
                    Facility._chinese_font = pygame.font.Font(selected_font, 24)
                else:
                    raise Exception("No font found")
            except:
                Facility._chinese_font = pygame.font.Font(None, 24)
    
    def __init__(self, facility_type, x, y, width, height):
        self.type = facility_type
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.items = []
        self.cooking = False
        self.cook_timer = 0
        self.cook_duration = 0
        self.current_dish = None
        
        if self.type == "fridge":
            self.color = LIGHT_BLUE
            self.name = "冰箱"
        elif self.type == "stove":
            self.color = ORANGE
            self.name = "炉灶"
        elif self.type == "counter":
            self.color = LIGHT_BROWN
            self.name = "操作台"
        elif self.type == "serving":
            self.color = GREEN
            self.name = "上菜区"
        else:
            self.color = GRAY
            self.name = "设施"
            
    def take_item(self):
        if self.type == "stove" and self.current_dish and not self.cooking:
            item = self.current_dish
            self.current_dish = None
            return item
        if self.items:
            return self.items.pop()
        return None
        
    def place_item(self, item):
        if self.type == "counter":
            self.items.append(item)
            return True
        elif self.type == "stove" and not self.cooking and not self.current_dish:
            self.current_dish = item
            return True
        return False
        
    def start_cooking(self):
        if self.type == "stove" and self.current_dish and not self.cooking:
            self.cooking = True
            self.cook_duration = 5
            self.cook_timer = self.cook_duration
            
    def update(self):
        if self.cooking:
            self.cook_timer -= 1/FPS
            if self.cook_timer <= 0:
                self.cooking = False
                self.current_dish = "cooked_" + self.current_dish
                
    def render(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        
        text = Facility._chinese_font.render(self.name, True, BLACK)
        text_rect = text.get_rect(center=(self.x + self.width//2, self.y + self.height//2))
        screen.blit(text, text_rect)
        
        if self.type == "stove":
            if self.cooking:
                progress = 1 - (self.cook_timer / self.cook_duration)
                progress_width = self.width * progress
                pygame.draw.rect(screen, RED, (self.x, self.y - 10, progress_width, 5))
            if self.current_dish:
                status = "烹饪中..." if self.cooking else self.current_dish
                item_text = Facility._chinese_font.render(status, True, BLACK)
                screen.blit(item_text, (self.x + 5, self.y + 5))
        elif self.items:
            item_text = Facility._chinese_font.render(f"x{len(self.items)}", True, BLACK)
            screen.blit(item_text, (self.x + 5, self.y + 5))
