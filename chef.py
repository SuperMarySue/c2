import pygame
from constants import *

class Chef:
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.width = CHEF_SIZE
        self.height = CHEF_SIZE
        self.speed = CHEF_SPEED
        self.stamina = MAX_STAMINA
        self.skill_active = False
        self.skill_timer = 0
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
    def update(self, keys, facilities):
        dx = 0
        dy = 0
        current_speed = self.speed * (SKILL_SPEED_MULTIPLIER if self.skill_active else 1)
        
        if keys[pygame.K_w]:
            dy = -current_speed
        if keys[pygame.K_s]:
            dy = current_speed
        if keys[pygame.K_a]:
            dx = -current_speed
        if keys[pygame.K_d]:
            dx = current_speed
            
        new_x = self.x + dx
        new_y = self.y + dy
        
        new_rect = pygame.Rect(new_x, new_y, self.width, self.height)
        can_move_x = True
        can_move_y = True
        
        for facility in facilities:
            if new_rect.colliderect(facility.rect):
                if pygame.Rect(new_x, self.y, self.width, self.height).colliderect(facility.rect):
                    can_move_x = False
                if pygame.Rect(self.x, new_y, self.width, self.height).colliderect(facility.rect):
                    can_move_y = False
                    
        if can_move_x:
            self.x = new_x
        if can_move_y:
            self.y = new_y
            
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        self.y = max(0, min(self.y, SCREEN_HEIGHT - self.height))
        
        self.rect.x = self.x
        self.rect.y = self.y
        
        if self.skill_active:
            self.skill_timer -= 1
            if self.skill_timer <= 0:
                self.skill_active = False
                
    def use_skill(self, resource_system):
        if not self.skill_active and self.stamina >= 20:
            self.skill_active = True
            self.skill_timer = 180
            resource_system.drain_stamina(20)
            
    def render(self, screen):
        pygame.draw.rect(screen, CHEF_COLOR, self.rect)
        
        if self.skill_active:
            pygame.draw.circle(screen, YELLOW, (self.x + self.width//2, self.y + self.height//2), self.width//2 + 5, 2)
