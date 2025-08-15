import pygame
import os
from os.path import join
from random import randint, uniform

bpath = os.getcwd()
# pygame setup
pygame.init()
WIDTH, HEIGHT = 1280, 720
pygame.display.set_caption("Derby Laser")
display_surface = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True

# colors 
cosmos = "#001e3c"

# objects 
class car(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__(groups)
        self.image = pygame.image.load(join("Images", "spacecar","spacecar1","spacecar_run.png")).convert_alpha()
        self.rect = self.image.get_frect(center = (WIDTH//2,HEIGHT//2))
        self.direction = pygame.math.Vector2(0,0)
        self.speed = 300
        #laser cooldown
        self.can_shoot = True
        self.shoot_time = 0
        self.cooldown = 300
        self.lives = 5
    def laser_timer(self):
        if not self.can_shoot:
            current_time = pygame.time.get_ticks()
            if current_time-laser_time >= self.cooldown:
                self.can_shoot = True
    def update(self,dt):
        keys = pygame.key.get_pressed()
        self.rect.center += self.direction * self.speed * dt
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a]) 
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        self.direction = self.direction.normalize() if self.direction else self.direction
        # car death if it lives reach 0
        if self.lives <= 0:
            self.kill()

class star(pygame.sprite.Sprite):
    def __init__(self, groups, surf):
        super().__init__(groups)
        self.image = surf
        self.position = [randint(0, WIDTH), randint(0, HEIGHT)]
        self.rect = self.image.get_frect (center = self.position)
    def update(self,dt):
        pass

class laser(pygame.sprite.Sprite):
    def __init__(self,surf,pos, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom = pos)
    def update(self, dt):
        self.rect.centery -= 1600 * dt
        if self.rect.bottom < 0:
            self.kill()


class debris(pygame.sprite.Sprite):
    def __init__(self, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.position = [randint(0, WIDTH), randint (-200 , 0)]
        self.rect = self.image.get_frect(midbottom = self.position)
        self.direction = pygame.Vector2((uniform(-0.5,0.5)), 1)
        self.speed = randint(200, 400)
    def update(self,dt):
        self.rect.center += dt * self.direction * self.speed
        if self.rect.top > HEIGHT :
            self.kill()
        #COLLISIONS
        if self.rect.colliderect(car.rect):
            self.kill()
            car.lives -= 1

# surfaces
star_surf = pygame.image.load(join("Images", "background", "star1", "star1_1.png")).convert_alpha()
debris1_surf = pygame.image.load(join("Images","obstacle","debris1","debris1_1.png")).convert_alpha()
laser_surf = pygame.image.load(join("Images", "Laser", "Laser1.png")).convert_alpha()

#Sprite Groups
sprites1 = pygame.sprite.Group()
obstacles = pygame.sprite.Group()
firearms = pygame.sprite.Group()
# instances
for i in range(20):
    star(sprites1, star_surf)
car = car(sprites1)

# events
# spawn debris
deb_ev = pygame.event.custom_type()
pygame.time.set_timer(deb_ev, 500)
while running:
    dt = clock.tick(75)/1000 #limits FPS to 60 while maintaining same speed of motion
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == deb_ev:
            debris(debris1_surf, (obstacles, sprites1))
    # collisions between sprite groups
    collisions = pygame.sprite.groupcollide(obstacles, firearms, True, True)
    # input
    skeys = pygame.key.get_just_pressed()
    # Laser deployment
    if skeys[pygame.K_SPACE] and car.can_shoot:
        laser(laser_surf, car.rect.midtop, (firearms,sprites1))
        laser_time = pygame.time.get_ticks()
        car.can_shoot = False 

    car.laser_timer()

    # fill the screen with a color to wipe away anything from last frame
    display_surface.fill(cosmos)


    # RENDER YOUR GAME HERE
    sprites1.update(dt)
    sprites1.draw(display_surface)
    #display_surface.blit(debris1_surf, debris1_rect)
    #display_surface.blit(laser_surf, laser_rect)

    '''# bounce car
    if car_rect.left < 0 or car_rect.right > WIDTH :
        car_direction.x = car_direction.x * -1
    if car_rect.top <0 or car_rect.bottom > HEIGHT :
        car_direction.y = car_direction.y * -1'''
    # car movement
    '''car_rect.center += car_direction * car_speed * dt'''
    
    # flip() the display to put your work on screen
    pygame.display.update()

pygame.quit()