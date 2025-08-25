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
final_score = 0

# colors 
cosmos = "#001e3c"
milk = '#fefefa'

# surfaces/imports
star_surf = pygame.image.load(join("Images", "background", "star1", "star1_1.png")).convert_alpha()
star2_surf =pygame.image.load(join("Images", "background", "star2", "star2_1.png")).convert_alpha()
star_w = int(star_surf.get_width())
star_h = int(star_surf.get_height())
debris1_surf = pygame.image.load(join("Images","obstacle","debris1","debris1_1.png")).convert_alpha()
laser_surf = pygame.image.load(join("Images", "Laser", "Laser1.png")).convert_alpha()
heart_surf = pygame.image.load(join("Images", "background", "hearts", "hearts1.png" )).convert_alpha()
Font1 = pygame.font.Font(join("Fonts", "marlon.ttf"),size=48)
explosion_frames = [pygame.image.load(join("Images","obstacle", "debris_1_bframes",f"Debris1_Blast000864{i:02}.png")).convert_alpha()  for i in range(48)]
laser_sound = pygame.mixer.Sound(join("Audios","shoot","shoot-5.mp3"))
laser_sound.set_volume(0.25)
explode_sound = pygame.mixer.Sound(join("Audios", "explode","rock-destroy.mp3"))
explode_sound.set_volume(0.25)
damage_sound = pygame.mixer.Sound(join("Audios", "damage", "damage1.mp3"))
damage_sound.set_volume(0.5)
game_music = pygame.mixer.Sound(join("Audios", "music", "DerbyLaserMusicLoop.mp3"))
game_music.set_volume(0.5)
game_music.play(loops= -1)

# objects 
class car(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__(groups)
        self.image = pygame.image.load(join("Images", "spacecar","spacecar1","spacecar_run.png")).convert_alpha()
        self.rect = self.image.get_frect(center = (WIDTH//2,HEIGHT//2))
        self.mask = pygame.mask.from_surface(self.image)
        self.direction = pygame.math.Vector2(0,0)
        self.speed = 300
        self.alive_flag = True
        #laser cooldown
        self.can_shoot = True
        self.shoot_time = 0
        self.cooldown = 300
        self.lives = 5
        self.kill_count = 0
    def laser_timer(self):
            if self.alive() and not self.can_shoot:
                current_time = pygame.time.get_ticks()
                if current_time-laser_time >= self.cooldown:
                    self.can_shoot = True
    def update(self,dt):
        keys = pygame.key.get_pressed()
        self.rect.center += self.direction * self.speed * dt
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a]) 
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        self.direction = self.direction.normalize() if self.direction else self.direction
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.bottom > HEIGHT + 30:
            self.rect.bottom = HEIGHT + 30
        if self. rect.top < 10:
            self.rect.top = 10
        # car death if it lives reach 0
        if self.lives <= 0:
            self.kill()
            self.can_shoot = False
            self.alive_flag = False

class star(pygame.sprite.Sprite):
    def __init__(self, groups, surf):
        super().__init__(groups)
        self.position = randint(0, WIDTH), randint(0, HEIGHT)
        self.scale_factor = randint(25,100)/100
        self.nw = (surf.get_width()) * self.scale_factor
        self.nh = (surf.get_height()) * self.scale_factor
        self.image = pygame.transform.smoothscale(surf,(self.nw, self.nh))
        self.rect = self.image.get_frect (center = self.position)
    def update(self,dt):
        pass

class laser(pygame.sprite.Sprite):
    def __init__(self,surf,pos, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(midbottom = pos)
        self.mask = pygame.mask.from_surface(self.image)
    def update(self, dt):
        self.rect.centery -= 1600 * dt
        if self.rect.bottom < 0:
            self.kill()

class debrisexplosion(pygame.sprite.Sprite):
    def __init__(self,frames, pos, groups):
        super().__init__(groups)
        self.frame_index = 0
        self.frames = frames
        self.speed = 100
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_frect(center = pos)
    def update(self, dt):
        self.frame_index += self.speed * dt
        if self.frame_index < len(self.frames):
            self.image = self.frames[int(self.frame_index) % len(self.frames)]
        else:
            self.kill()

class debris(pygame.sprite.Sprite):
    def __init__(self, surf, groups):
        super().__init__(groups)
        self.ogsurf = surf
        self.image = self.ogsurf
        self.position = [randint(0, WIDTH), randint (-200 , 0)]
        self.rect = self.image.get_frect(midbottom = self.position)
        self.mask = pygame.mask.from_surface(self.image)
        self.direction = pygame.Vector2((uniform(-0.5,0.5)), 1)
        self.speed = randint(200, 400)
        self.rotate = 0
        self.rotospeed = randint(20, 50)
    def update(self,dt):
        if WIDTH < self.rect.centerx or 0 > self.rect.centerx :
            self.direction.x *= -1
        self.rotate += self.rotospeed * dt
        self.image = pygame.transform.rotozoom(self.ogsurf,(self.rotate),1)
        self.rect = self.image.get_frect(center = self.rect.center)
        self.rect.center += dt * self.direction * self.speed
        if self.rect.top > HEIGHT :
            self.kill()

class Heart(pygame.sprite.Sprite):
    def __init__(self, surf, pos,groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(topleft = pos)
    

# functions
def update_lives(image, lives, group):
        group.empty()

        spacing = 5
        total_width = lives * (image.get_width() + spacing) - spacing
        start_x = (WIDTH - total_width) // 2
        y = HEIGHT - image.get_height() - 20  # bottom padding

        for i in range(lives):
            x = start_x + i * (image.get_width() + spacing)
            Heart(image, (x, y), group)

def collide():
    if car.alive_flag and pygame.sprite.spritecollide(car, obstacles, True, pygame.sprite.collide_mask):
        car.lives -= 1
        damage_sound.play()
    for laser_ent in firearms:
        collided_obj = pygame.sprite.spritecollide(laser_ent, obstacles, dokill=False)
        if collided_obj:
            laser_ent.kill()
            for obstacle in collided_obj:
                burst_center = obstacle.rect.center
                debrisexplosion(explosion_frames, burst_center, sprites1)
                explode_sound.play()
                obstacle.kill()
            car.kill_count += 1

def score_card(score, dt):
    
    score_surf = Font1.render(str(final_score),True, color=milk)
    score_rect = score_surf.get_frect(midtop = (WIDTH//2, 100))
    display_surface.blit(score_surf, score_rect)
    pygame.draw.rect(display_surface, milk, score_rect.inflate(20,4).move(0,-5),5,10,10)

def score():
    global final_score
    if car.alive_flag:
        scorepoints = int(pygame.time.get_ticks()/1000) + (car.kill_count*10)
        final_score = scorepoints
    return final_score

def draw_hearts(lives, surface):
    pass
#Sprite Groups
sprites1 = pygame.sprite.Group()
obstacles = pygame.sprite.Group()
firearms = pygame.sprite.Group()
hearts1 = pygame.sprite.Group()

# instances
for i in range(10):
    star(sprites1, star_surf)
for i in range(10):
    star(sprites1, star2_surf)
car = car(sprites1)

# events
# spawn debris
deb_ev = pygame.event.custom_type()
pygame.time.set_timer(deb_ev, 500)
while running:
    dt = clock.tick(75)/1000 #limits FPS to 75 while maintaining same speed of motion
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == deb_ev:
            debris(debris1_surf, (obstacles, sprites1))
    # input
    skeys = pygame.key.get_just_pressed()
    # Laser deployment
    if skeys[pygame.K_SPACE] and car.can_shoot:
        laser(laser_surf, car.rect.midtop, (firearms,sprites1))
        laser_sound.play()
        laser_time = pygame.time.get_ticks()
        car.can_shoot = False

    car.laser_timer()

         
    # fill the screen with a color to wipe away anything from last frame
    display_surface.fill(cosmos)


    # RENDER YOUR GAME HERE
    sprites1.update(dt)
    sprites1.draw(display_surface)
    Heart(heart_surf,(10,10), hearts1)
    update_lives(heart_surf,car.lives,hearts1)    
    hearts1.draw(display_surface)
    score_card(score(), dt)
    collide()
    
    # flip() the display to put your work on screen
    pygame.display.update()

pygame.quit()