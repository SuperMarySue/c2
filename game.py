import pygame
import sys
import os
from constants import *
from constants import INGREDIENTS
from chef import Chef
from ui import UI
from facility import Facility
from order import OrderSystem
from resource import ResourceSystem

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.state = MENU
        self.chef = Chef()
        self.ui = UI()
        self.resource_system = ResourceSystem()
        self.order_system = OrderSystem()
        self.facilities = self.create_facilities()
        self.held_item = None
        self.running = True
        self.selected_ingredient = 0
        self.init_fonts()
        
    def init_fonts(self):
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
                self.font_chinese_large = pygame.font.Font(selected_font, 74)
                self.font_chinese_medium = pygame.font.Font(selected_font, 36)
                self.font_chinese_small = pygame.font.Font(selected_font, 20)
            else:
                raise Exception("No font found")
        except:
            self.font_chinese_large = pygame.font.Font(None, 74)
            self.font_chinese_medium = pygame.font.Font(None, 36)
            self.font_chinese_small = pygame.font.Font(None, 20)
        
    def create_facilities(self):
        Facility.init_font()
        facilities = []
        facilities.append(Facility("fridge", 50, 200, 100, 150))
        facilities.append(Facility("stove", 250, 200, 100, 100))
        facilities.append(Facility("counter", 450, 200, 150, 80))
        facilities.append(Facility("serving", 700, 200, 100, 80))
        return facilities
        
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
            
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                sys.exit()
                
            if self.state == MENU:
                self.handle_menu_events(event)
            elif self.state == PLAYING:
                self.handle_playing_events(event)
            elif self.state == PAUSED:
                self.handle_pause_events(event)
            elif self.state == SETTLEMENT:
                self.handle_settlement_events(event)
                
    def handle_menu_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.state = PLAYING
                
    def handle_playing_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = PAUSED
            elif event.key == pygame.K_SPACE:
                self.chef.use_skill(self.resource_system)
            elif event.key == pygame.K_e:
                self.interact_with_facility()
            elif event.key == pygame.K_1:
                self.selected_ingredient = 0
            elif event.key == pygame.K_2:
                self.selected_ingredient = 1
            elif event.key == pygame.K_3:
                self.selected_ingredient = 2
                
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.handle_mouse_click()
                
    def handle_pause_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = PLAYING
                
    def handle_settlement_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self.state = MENU
                
    def handle_mouse_click(self):
        mouse_pos = pygame.mouse.get_pos()
        ingredient_types = list(INGREDIENTS.keys())
        
        if self.held_item is None:
            for facility in self.facilities:
                if facility.rect.collidepoint(mouse_pos):
                    if facility.type == "fridge":
                        ingredient_type = ingredient_types[self.selected_ingredient]
                        if self.resource_system.inventory.get(ingredient_type, 0) > 0:
                            self.resource_system.use_ingredient(ingredient_type)
                            self.held_item = ingredient_type
                            break
                    else:
                        self.held_item = facility.take_item()
                        if self.held_item:
                            break
        else:
            for facility in self.facilities:
                if facility.rect.collidepoint(mouse_pos):
                    if facility.type == "serving":
                        reward = self.order_system.serve_order(0)
                        if reward > 0:
                            self.resource_system.add_gold(reward)
                            self.held_item = None
                            break
                    else:
                        if facility.place_item(self.held_item):
                            self.held_item = None
                            break
                        
    def interact_with_facility(self):
        for facility in self.facilities:
            if self.chef.rect.colliderect(facility.rect):
                if facility.type == "fridge":
                    self.resource_system.show_inventory = not self.resource_system.show_inventory
                elif facility.type == "stove":
                    facility.start_cooking()
                    
    def update(self):
        if self.state == PLAYING:
            keys = pygame.key.get_pressed()
            self.chef.update(keys, self.facilities)
            self.order_system.update()
            self.resource_system.update()
            
            for facility in self.facilities:
                facility.update()
                
    def render(self):
        self.screen.fill(WHITE)
        
        if self.state == MENU:
            self.render_menu()
        elif self.state == PLAYING:
            self.render_playing()
        elif self.state == PAUSED:
            self.render_pause()
        elif self.state == SETTLEMENT:
            self.render_settlement()
            
        pygame.display.flip()
        
    def render_menu(self):
        text = self.font_chinese_large.render("餐厅模拟器", True, BLACK)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
        self.screen.blit(text, text_rect)
        
        text = self.font_chinese_medium.render("点击开始游戏", True, BLACK)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 50))
        self.screen.blit(text, text_rect)
        
    def render_playing(self):
        for facility in self.facilities:
            facility.render(self.screen)
            
        self.chef.render(self.screen)
        
        if self.held_item:
            mouse_pos = pygame.mouse.get_pos()
            ingredient_color = INGREDIENTS.get(self.held_item, {}).get("color", RED)
            pygame.draw.circle(self.screen, ingredient_color, mouse_pos, 15)
            item_name = INGREDIENTS.get(self.held_item, {}).get("name", self.held_item)
            text = self.font_chinese_small.render(item_name, True, BLACK)
            self.screen.blit(text, (mouse_pos[0] + 20, mouse_pos[1] - 10))
            
        self.ui.render(self.screen, self.resource_system, self.order_system, self.chef)
        self.render_selected_ingredient()
        
    def render_pause(self):
        self.render_playing()
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        text = self.font_chinese_large.render("暂停", True, WHITE)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(text, text_rect)
        
    def render_settlement(self):
        text = self.font_chinese_large.render("打烊结算", True, BLACK)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
        self.screen.blit(text, text_rect)
        
        text = self.font_chinese_medium.render(f"今日收入: {self.resource_system.daily_income} 金币", True, BLACK)
        text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.screen.blit(text, text_rect)
        
    def render_selected_ingredient(self):
        ingredient_types = list(INGREDIENTS.keys())
        if 0 <= self.selected_ingredient < len(ingredient_types):
            ingredient = ingredient_types[self.selected_ingredient]
            ingredient_info = INGREDIENTS[ingredient]
            
            bar_y = SCREEN_HEIGHT - 80
            start_x = 20
            x = start_x + self.selected_ingredient * 120
            
            pygame.draw.rect(self.screen, YELLOW, (x - 5, bar_y + 5, 110, 60), 3)
