import pygame
import os
from constants import *

class UI:
    def __init__(self):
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
                self.font_large = pygame.font.Font(selected_font, 36)
                self.font_medium = pygame.font.Font(selected_font, 28)
                self.font_small = pygame.font.Font(selected_font, 20)
            else:
                raise Exception("No font found")
        except:
            self.font_large = pygame.font.Font(None, 36)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_small = pygame.font.Font(None, 20)
        
    def render(self, screen, resource_system, order_system, chef):
        self.render_gold(screen, resource_system.gold)
        self.render_stamina(screen, resource_system.stamina)
        self.render_orders(screen, order_system)
        self.render_inventory_bar(screen, resource_system)
        
    def render_gold(self, screen, gold):
        gold_text = self.font_large.render(f"金币: {gold}", True, BLACK)
        gold_rect = gold_text.get_rect(topleft=(20, 20))
        screen.blit(gold_text, gold_rect)
        
    def render_stamina(self, screen, stamina):
        stamina_bar_width = 200
        stamina_bar_height = 20
        stamina_x = 20
        stamina_y = 70
        
        pygame.draw.rect(screen, GRAY, (stamina_x, stamina_y, stamina_bar_width, stamina_bar_height))
        
        fill_width = (stamina / MAX_STAMINA) * stamina_bar_width
        stamina_color = GREEN if stamina > 30 else RED
        pygame.draw.rect(screen, stamina_color, (stamina_x, stamina_y, fill_width, stamina_bar_height))
        
        stamina_text = self.font_small.render(f"体力: {int(stamina)}/{MAX_STAMINA}", True, BLACK)
        screen.blit(stamina_text, (stamina_x, stamina_y - 20))
        
    def render_orders(self, screen, order_system):
        orders = order_system.get_active_orders()
        start_y = 20
        x = SCREEN_WIDTH - 250
        
        title = self.font_medium.render("当前订单", True, BLACK)
        screen.blit(title, (x, start_y))
        
        for i, order in enumerate(orders):
            order_y = start_y + 40 + i * 100
            
            pygame.draw.rect(screen, LIGHT_GRAY, (x, order_y, 230, 90))
            
            recipe_name = self.font_small.render(order.recipe["name"], True, BLACK)
            screen.blit(recipe_name, (x + 10, order_y + 10))
            
            customer_text = self.font_small.render(f"顾客: {order.customer['name']}", True, BLACK)
            screen.blit(customer_text, (x + 10, order_y + 35))
            
            time_color = RED if order.remaining_time < 10 else BLACK
            time_text = self.font_small.render(f"剩余时间: {int(order.remaining_time)}s", True, time_color)
            screen.blit(time_text, (x + 10, order_y + 60))
            
    def render_inventory_bar(self, screen, resource_system):
        bar_y = SCREEN_HEIGHT - 80
        bar_height = 70
        
        pygame.draw.rect(screen, DARK_GRAY, (0, bar_y, SCREEN_WIDTH, bar_height))
        
        start_x = 20
        spacing = 120
        
        for i, (ingredient, count) in enumerate(resource_system.inventory.items()):
            x = start_x + i * spacing
            
            pygame.draw.rect(screen, LIGHT_GRAY, (x, bar_y + 10, 100, 50))
            
            color = INGREDIENTS[ingredient]["color"]
            pygame.draw.circle(screen, color, (x + 25, bar_y + 35), 15)
            
            name_text = self.font_small.render(INGREDIENTS[ingredient]["name"], True, BLACK)
            screen.blit(name_text, (x + 45, bar_y + 15))
            
            count_text = self.font_small.render(f"x{count}", True, BLACK)
            screen.blit(count_text, (x + 45, bar_y + 40))
