import pygame
import os
from os.path import join

bpath = os.getcwd()
# pygame setup
pygame.init()
display_surface = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

# colors 
cosmos = "#001e3c"

# surfaces
surf1h = 100
surf1w = 200
surf1=pygame.Surface((100,200))
surf1.fill('lightblue')
surf1x, surf1y = 100, 150
scar = pygame.image.load(join("Images", "spacecar","spacecar1","spacecar_run.png"))


while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # fill the screen with a color to wipe away anything from last frame
    display_surface.fill(cosmos)
    display_surface.blit(scar, (surf1x,surf1y))
    surf1x+=1

    # RENDER YOUR GAME HERE

    # flip() the display to put your work on screen
    pygame.display.update()

    clock.tick(60)  # limits FPS to 60
pygame.quit()