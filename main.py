import pygame
import sys
from game import Game

def main():
    pygame.init()
    pygame.display.set_caption("餐厅模拟器")
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
