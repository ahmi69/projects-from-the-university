import pygame
from pygame.locals import (
    QUIT,
    K_LEFT,
    K_RIGHT,
    K_LSHIFT,
    K_e,
    K_SPACE,
    KEYDOWN,
)

from pygame.sprite import Sprite 
from abc import ABC, abstractmethod
from time import time


SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600
PLAYER_X = 370

DIALOG_BG_PATH = './img/dialog.png'
FONT_PATH      = 'minecraft.ttf'
FONT_SIZE            = 20      
DIALOG_PADDING_X     = 40     
DIALOG_PADDING_Y     = 25     
CHAR_DELAY           = 0.04   
DIALOG_OFFSET_X      = 20      
DIALOG_LINE_SPACING  =10

dial0 = dial1 = True

INVENTORY_VISIBILITY = {
    0: True,
    1: True,
    2: True,
    3: False, 
    4: False,
    5: False
}

class DialogueManager:
    def __init__(self, screen):
        self.screen         = screen
        self.font           = pygame.font.Font(FONT_PATH, FONT_SIZE)
        self.dialogues      = {}    
        self.plates         = {}    
        self.current        = ''   
        self.start_time     = 0
        self.active         = False
        self.dialogue_index = 0    
        self.current_plate  = None 

    def set_dialogue(self, loc_id, texts, plate_path=None):
        self.dialogues[loc_id] = texts
        if plate_path:
            self.plates[loc_id] = plate_path
        elif loc_id in self.plates:
            del self.plates[loc_id]

    def start(self, loc_id):
        texts = self.dialogues.get(loc_id, [])
        if not texts:
            return
        self.dialogue_index = 0
        self.current        = texts[0]
        self.start_time     = pygame.time.get_ticks() / 1000.0
        self.active         = True
        plate_path = self.plates.get(loc_id)
        if plate_path:
            self.current_plate = pygame.image.load(plate_path).convert_alpha()
        else:
            self.current_plate = None

    def handle(self, events, loc_id):
        if not self.active:
            return
        for ev in events:
            if ev.type == KEYDOWN and ev.key == K_SPACE:
                elapsed = pygame.time.get_ticks() / 1000.0 - self.start_time
                if elapsed >= len(self.current) * CHAR_DELAY:
                    texts = self.dialogues.get(loc_id, [])
                    if self.dialogue_index + 1 < len(texts):
                        self.dialogue_index += 1
                        self.current        = texts[self.dialogue_index]
                        self.start_time     = pygame.time.get_ticks() / 1000.0
                    else:
                        self.active = False
                    return
        dlg_img  = pygame.image.load(DIALOG_BG_PATH).convert_alpha()
        dlg_rect = dlg_img.get_rect(
            midbottom=(SCREEN_WIDTH//2 +80  + DIALOG_OFFSET_X, SCREEN_HEIGHT - 10)
        )
        self.screen.blit(dlg_img, dlg_rect)
        if self.current_plate:
            plate_rect = self.current_plate.get_rect()
            plate_rect.topright = dlg_rect.topright 
            plate_rect.y -= 30
            self.screen.blit(self.current_plate, plate_rect)
        elapsed    = pygame.time.get_ticks() / 1000.0 - self.start_time
        num_chars  = min(len(self.current), int(elapsed / CHAR_DELAY))
        text_chunk = self.current[:num_chars]
        self._render_wrapped(text_chunk, dlg_rect)

    def _render_wrapped(self, text, dlg_rect):
        max_w = dlg_rect.width  - 2 * DIALOG_PADDING_X
        x     = dlg_rect.left   + DIALOG_PADDING_X
        y     = dlg_rect.top    + DIALOG_PADDING_Y
        line  = ''
        lh    = self.font.get_linesize()

        for ch in text:
            if ch == '\n':
                img = self.font.render(line, True, (255,255,255))
                self.screen.blit(img, (x, y))
                y += lh + DIALOG_LINE_SPACING
                line = ''
                continue
            test = line + ch
            if self.font.size(test)[0] <= max_w:
                line = test
            else:
                img = self.font.render(line, True, (255,255,255))
                self.screen.blit(img, (x, y))
                y += lh + DIALOG_LINE_SPACING
                line = ch
        if line:
            img = self.font.render(line, True, (255,255,255))
            self.screen.blit(img, (x, y))

SLOT_SIZE = 90          
SLOT_SPACING = 1      
INVENTORY_VISIBILITY = {
    0: True, 
    1: True,   
    2: True 
}
class InventorySlot:
    def __init__(self, x, y):
        self.image = pygame.image.load('./img/инвентарь.png').convert_alpha()
        self.image = pygame.transform.scale(self.image, (SLOT_SIZE, SLOT_SIZE))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.item = None
    
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        if self.item:
            item_img = pygame.transform.scale(self.item, (SLOT_SIZE-20, SLOT_SIZE-20))
            surface.blit(item_img, item_img.get_rect(center=self.rect.center))

class Player(Sprite): 
    def __init__(self): 
        super().__init__() 
        self.image_sheet = pygame.image.load('./img/dd.png').convert_alpha()
        self.sit_image_sprite = pygame.image.load('./img/d-sit.png').convert_alpha()
        self.frames = []
        fw = self.image_sheet.get_width() // 7
        fh = self.image_sheet.get_height() // 2
        self.d = 0
        self.cf = 0 
        for i in range(2):
            for j in range(7):
                self.frames.append(self.image_sheet.subsurface(
                    pygame.Rect(j * fw, i * fh, fw, fh)
                ))
        
        if self.frames:
             self.image = self.frames[self.d * 7 + (self.cf // 4)] 
        else: 
            default_fw = self.image_sheet.get_width() // 7 if hasattr(self, 'image_sheet') else 50
            default_fh = self.image_sheet.get_height() // 2 if hasattr(self, 'image_sheet') else 50
            temp_surface = pygame.Surface((default_fw, default_fh), pygame.SRCALPHA)
            temp_surface.fill((0,0,0,0)) 
            self.image = temp_surface 
            
        self.rect = self.image.get_rect(center=(200, PLAYER_X))
        self.dx = self.dy = 0
        self.is_sitting = False

    def do_sit(self, position=None):
        self.is_sitting = True
        self.image = self.sit_image_sprite
        orig_center = self.rect.center
        self.rect = self.image.get_rect() 
        if position:
            self.rect.center = position
        else:
            self.rect.center = orig_center
        self.dx = 0

    def stand_up(self):
        self.is_sitting = False
        self.cf = 0 
        current_standing_image = self.frames[self.d * 7]
        orig_center = self.rect.center
        self.rect = current_standing_image.get_rect()
        self.rect.center = orig_center
        self.image = current_standing_image 

    def draw(self, surface):
        image_to_draw = self.image 

        if not self.is_sitting:
            if not self.frames: return 
            frame_in_direction = self.cf // 4 
            actual_frame_index = (self.d * 7) + frame_in_direction
            
            if frame_in_direction >= 7: 
                frame_in_direction = 0
                self.cf = 0 
                actual_frame_index = (self.d * 7) + frame_in_direction

            if actual_frame_index >= len(self.frames): 
                 actual_frame_index = self.d * 7 if self.frames else 0
                 if actual_frame_index >= len(self.frames) and self.frames: 
                     actual_frame_index = 0


            if self.frames: 
                image_to_draw = self.frames[actual_frame_index] 
                self.image = image_to_draw 
            self.cf += 1
        
        surface.blit(image_to_draw, self.rect)

    def do_move(self):
        if not self.is_sitting:
            self.rect.move_ip(self.dx, self.dy)
        self.dx = 0

    def update_state(self, pressed_keys):
        if self.is_sitting:
            self.dx = 0
            return
        old_d = self.d
        current_dx = 0
        
        if pressed_keys[K_LEFT]:
            current_dx = -7
            self.d = 1
            if pressed_keys[K_LSHIFT]:
                current_dx = -12
        if pressed_keys[K_RIGHT]:
            current_dx = 7
            self.d = 0
            if pressed_keys[K_LSHIFT]:
                current_dx = 12
        
        self.dx = current_dx

        if old_d != self.d:
            self.cf = 0 
        
        if self.dx == 0 and not self.is_sitting:
             self.cf = 0 

        next_rect = self.rect.copy()
        next_rect.x += self.dx

        if next_rect.left < 0:
            self.dx = -self.rect.left
        if next_rect.right > SCREEN_WIDTH:
            self.dx = SCREEN_WIDTH - self.rect.right


class Enemy(Sprite, ABC): 
    def __init__(self, path): 
        super().__init__()
        self.spritesheet = pygame.image.load(path).convert_alpha()
        self.dx = 0
        self.dy = 0
        self.c = 1
        self.frames = []
        self.cf = 0
        
        temp_surface = pygame.Surface((50,50), pygame.SRCALPHA)
        temp_surface.fill((0,0,0,0))
        self.image = temp_surface
        self.rect = self.image.get_rect()

    def draw(self, surface):
        if not self.frames: 
            if hasattr(self, 'spritesheet') and self.spritesheet: 
                 surface.blit(self.spritesheet, self.rect)
            return
       
        frame_index = self.cf // 6
        if frame_index >= len(self.frames): frame_index = len(self.frames) - 1
        if frame_index < 0: frame_index = 0
            
        image_to_draw = self.frames[frame_index]

        if hasattr(self, 'facing_right') and not self.facing_right:
            image_to_draw = pygame.transform.flip(image_to_draw, True, False)
        elif self.dx < 0 and not hasattr(self, 'facing_right'): 
            image_to_draw = pygame.transform.flip(image_to_draw, True, False)
            
        surface.blit(image_to_draw, self.rect)
        self.cf += self.c
        if self.cf >= 17: 
            self.c = -1
        if self.cf <= 0 and self.c == -1: 
            self.c = 1
        
        max_cf_based_on_frames = (len(self.frames) * 6) -1 if self.frames else 0
        if self.cf > max_cf_based_on_frames + 5 : self.cf = max_cf_based_on_frames 
        if self.cf < -5 : self.cf = 0

    @abstractmethod
    def move(self):
        pass


class Zombie_1(Enemy):
    def __init__(self, path='./img/z-1.png', start_pos=(SCREEN_WIDTH + 100, PLAYER_X + 20)): 
        super().__init__(path)
        fw = self.spritesheet.get_width() // 3
        fh = self.spritesheet.get_height()
        
        for i in range(3):
            self.frames.append(self.spritesheet.subsurface(
                pygame.Rect(i * fw, 0, fw, fh)
            ))
        if self.frames:
            self.image = self.frames[0] 
        else:
            self.image = self.spritesheet 
        self.rect = self.image.get_rect(center=start_pos)
        self.dx = -7
        self.dy = 0
        self.cf = 0

    def move(self):
        self.rect.move_ip(self.dx, self.dy)
        

class Zombie_2(Enemy):
    def __init__(self, path='./img/z-2.png', start_pos=(-100, PLAYER_X + 10)): 
        super().__init__(path)
        fw = self.spritesheet.get_width() // 3
        fh = self.spritesheet.get_height()
        
        for i in range(3):
            self.frames.append(self.spritesheet.subsurface(
                pygame.Rect(i * fw, 0, fw, fh)
            ))
        
        if self.frames:
            self.image = self.frames[0] 
        else:
            self.image = self.spritesheet
        self.rect = self.image.get_rect(center=start_pos)
        self.dx = 6
        self.dy = 0
        self.cf = 0
        self.patrol_limit_left = -20 
        self.patrol_limit_right = SCREEN_WIDTH + 20 
        self.facing_right = True 

    def move(self):
        self.rect.move_ip(self.dx, self.dy)
        
        new_facing_right = self.facing_right
        if self.dx > 0 and self.rect.right > self.patrol_limit_right:
            self.rect.right = self.patrol_limit_right
            self.dx *= -1
            new_facing_right = False 
        elif self.dx < 0 and self.rect.left < self.patrol_limit_left:
            self.rect.left = self.patrol_limit_left
            self.dx *= -1
            new_facing_right = True
        
        if self.facing_right != new_facing_right:
            self.facing_right = new_facing_right


class Friend(Sprite): 
    def __init__(self): 
        super().__init__()
        self.image = pygame.image.load('./img/n-sit.png').convert_alpha()
        self.rect = self.image.get_rect(
            center=(900, PLAYER_X)
        )

    def draw(self, surface):
        surface.blit(self.image, self.rect)


pygame.init()
screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])

pygame.display.set_caption('Неуд по выживанию')
clock = pygame.time.Clock()
dialogue = DialogueManager(screen)


inventory_slots = [
    InventorySlot(10, SCREEN_HEIGHT - SLOT_SIZE - 10),       
    InventorySlot(10 + SLOT_SIZE + SLOT_SPACING, SCREEN_HEIGHT - SLOT_SIZE - 10),
    InventorySlot(10 + (SLOT_SIZE + SLOT_SPACING)*2, SCREEN_HEIGHT - SLOT_SIZE - 10)
]

dialogue.set_dialogue(3,     [
     "..."
        "Добро пожаловать в игру.",
        "Сегодня тебе предстоит непростой день...",
        "Жизнь студента полна сюрпризов, \nиногда не очень приятных.", 
        "Но ты не бойся, нам не привыкать.",
        "А теперь.."
        "Попробуй пережить этот день, удачи! "
        "..."
    ]
)

dialogue.set_dialogue(4, [
    "Ох...",
    "Снова проспала все пары в подвале универа.",
    "А ведь я просто хотела дремануть после\nпрограммирования!",
    "Надо бы перестать сидеть за домашкой по ночам.",
    "...",
    "Пора выбираться отсюда.",
    "..."
], plate_path='./img/Даминика.png')

dialogue.set_dialogue(5, [
    "Интересно,  почему так тихо? ",
    "Обычно даже под конец дня есть народ..",
    "Неужели я спала на столько долго..?\nУже все ушли?"
], plate_path='./img/Даминика.png')

dialogue.set_dialogue(0,[
    "А, нет, вроде кто-то есть.",
    "Что за странные звуки в коридоре..? \nКажется, кого-то довела учёба, ха-ха.",
    "Любопытно! Надо глянуть."],
    plate_path='./img/Даминика.png'
)
dialogue.set_dialogue(1, [
    "..!",
    "АААррррррггхХ!!" 
    ],
    plate_path='./img/Монстр.png'  
)
dialogue.set_dialogue(6, [
    "..!",
    "Скорее, сюда!" 
    ],
    plate_path='./img/Надя.png' 
)
dialogue.set_dialogue(2, ["Боже, что это было!?"], plate_path='./img/Даминика.png')




loc_id = 0
PLAYER_START_POS_LOC0 = (250, PLAYER_X)
PLAYER_SIT_TARGET_POS_LOC2 = (920, PLAYER_X)
game_over = False 
 
raw_background_paths = [
    './img/8.png',  
    './img/9.png', 
    './img/6.png',  
    './img/1.png',  
    './img/2.png',  
    './img/3.png', 
    './img/4.png'
]

backgrounds = []
for path in raw_background_paths:
    raw_bg = pygame.image.load(path).convert()
    scaled_bg = pygame.transform.scale(raw_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
    backgrounds.append(scaled_bg)

bg_map = {
    3: 0,
    4: 1,
    5: 2,
    0: 3,
    1: 4,
    2: 5,
    6: 6
}

player = Player()
enemy_1 = None
enemy_2 = None
friend = None
enemy_1_is_active = False

def go_to_location(new_location_id):
    global loc_id, player, enemy_1, enemy_2, friend, enemy_1_is_active, game_over
    global is_inventory_visible
    print("Goto:", loc_id, new_location_id)
    
    is_inventory_visible = INVENTORY_VISIBILITY.get(new_location_id, False)
    game_over = False
    
    player = Player()
    enemy_1 = None
    enemy_2 = None
    friend = None
    enemy_1_is_active = False

    if new_location_id == 3:
        player.rect.center = (SCREEN_WIDTH//2, PLAYER_X)
        dialogue.start(3)
    elif new_location_id == 4:
        player.rect.center = (SCREEN_WIDTH//2, PLAYER_X)
        dialogue.start(4)
    elif new_location_id == 5:
        player.rect.center = (SCREEN_WIDTH//2, PLAYER_X)
        dialogue.start(5)
    elif new_location_id == 6:
        player.rect.center = (SCREEN_WIDTH//2, PLAYER_X)
        dialogue.start(6)
    elif new_location_id == 0:
        player.rect.center = PLAYER_START_POS_LOC0
        if player.is_sitting: 
            player.stand_up()
        if dial0:
            dialogue.start(0)
    elif new_location_id == 1:  
        player.rect.center = (100, PLAYER_X)
        if player.is_sitting: 
            player.stand_up()
        if dial1:
            dialogue.start(1)
    elif new_location_id == 2: 
        player.do_sit(position=PLAYER_SIT_TARGET_POS_LOC2)
        friend = Friend()
        friend.rect.center = (860, PLAYER_X) 
        enemy_2 = Zombie_2(start_pos=(-100, PLAYER_X + 10))
        dialogue.start(2)

    loc_id = new_location_id  


    
def check_collisions(): 
    global game_over, player, enemy_1, enemy_2, enemy_1_is_active
    
    if game_over: 
        return

    if not player.is_sitting: 
        collided_enemy = None
        if enemy_1_is_active and enemy_1 and hasattr(player, 'rect') and hasattr(enemy_1, 'rect') and player.rect.colliderect(enemy_1.rect):
            collided_enemy = enemy_1
        elif enemy_2 and hasattr(player, 'rect') and hasattr(enemy_2, 'rect') and player.rect.colliderect(enemy_2.rect):
            collided_enemy = enemy_2
        
        if collided_enemy:
            game_over = True


def handle_location_3(events, keys):
    global loc_id
    
    screen.blit(backgrounds[ bg_map[loc_id] ], (0, 0))
    dialogue.handle(events, 3)
    
    if not dialogue.active:
        go_to_location(4)


def handle_location_4(events, keys):
    screen.blit(backgrounds[ bg_map[4] ], (0, 0))
    dialogue.handle(events, 4)
    if not dialogue.active:
        go_to_location(5)


def handle_location_5(events, keys):
    screen.blit(backgrounds[ bg_map[5] ], (0, 0))
    dialogue.handle(events, 5)
    if not dialogue.active:
        go_to_location(0)


def handle_location_6(events, keys):
    screen.blit(backgrounds[ bg_map[6] ], (0, 0))
    dialogue.handle(events, 6)
    if not dialogue.active:
        go_to_location(2)


def handle_location_0(events, keys):
    global loc_id, player

    screen.blit(backgrounds[3], (0, 0))  
    player.draw(screen)
    player.update_state(keys)

    dialogue.handle(events, 0)
    if not dialogue.active:
        player.do_move()

    if player.rect.right >= SCREEN_WIDTH - 10 and not player.is_sitting:
        go_to_location(1)
        return
    

def handle_location_1(events, keys):
    global loc_id, player, enemy_1, enemy_1_is_active

    player.update_state(keys)
    screen.blit(backgrounds[4], (0, 0))
    player.draw(screen)

    dialogue.handle(events, 1)
    if not dialogue.active:
        player.do_move()


    if not enemy_1_is_active and player.rect.centerx > SCREEN_WIDTH / 2 + 30 and not player.is_sitting:
        if not enemy_1:
            enemy_1 = Zombie_1(start_pos=(SCREEN_WIDTH + 50, PLAYER_X + 20))
        enemy_1_is_active = True

    if enemy_1_is_active and enemy_1:
        enemy_1.move() 
        if enemy_1.rect.right < 0:
            enemy_1 = None
            enemy_1_is_active = False
            
    check_collisions() 
    if game_over: return 

    if player.rect.left <= 10 and not player.is_sitting:
        go_to_location(0)
        return
    if enemy_1_is_active and player.rect.centerx < 300 and keys[K_LEFT] and not player.is_sitting:
        go_to_location(6)
        return

    if enemy_1:
        enemy_1.draw(screen)

def handle_location_2(events, keys):
    global loc_id, player, friend, enemy_2, PLAYER_SIT_TARGET_POS_LOC2

    for event in events:
        if event.type == KEYDOWN and event.key == K_e:
            if player.is_sitting:
                player.stand_up()
            else:
                dist_sq = (player.rect.centerx - PLAYER_SIT_TARGET_POS_LOC2[0])**2 + \
                          (player.rect.centery - PLAYER_SIT_TARGET_POS_LOC2[1])**2
                if dist_sq < (50 * 50):
                    player.do_sit(position=PLAYER_SIT_TARGET_POS_LOC2)

    player.update_state(keys)
    screen.blit(backgrounds[ bg_map[loc_id] ], (0, 0))
    
    if enemy_2:
        enemy_2.move() 

    check_collisions() 
    if game_over: return 

    if friend:
        friend.draw(screen)
    player.draw(screen)
    if enemy_2:
        enemy_2.draw(screen)

    dialogue.handle(events, 2)
    if not dialogue.active:
        player.do_move()
    

    if not player.is_sitting:
        dist_sq = (player.rect.centerx - PLAYER_SIT_TARGET_POS_LOC2[0])**2 + \
                  (player.rect.centery - PLAYER_SIT_TARGET_POS_LOC2[1])**2
        if dist_sq < (50 * 50):
            font = pygame.font.Font(FONT_PATH, FONT_SIZE)
            text = font.render("Нажми Е чтобы сесть", True, (186, 229, 238))
            text_rect = text.get_rect(center=(PLAYER_SIT_TARGET_POS_LOC2[0], PLAYER_SIT_TARGET_POS_LOC2[1] - 220))
            screen.blit(text, text_rect)

running = True
go_to_location(3)
button_font = pygame.font.Font(FONT_PATH, FONT_SIZE)
button_text_content = "Начать сначала"
button_text_surface = button_font.render(button_text_content, True, (0, 0, 0)) 
button_rect = button_text_surface.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 100))
button_color = (186, 229, 238) 
button_padding = 18
button_rect.width = button_text_surface.get_width() + 2 * button_padding
button_rect.height = button_text_surface.get_height() + 2 * button_padding
button_rect.center = (SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 100)

pygame.mixer.init()
theme = pygame.mixer.Sound('./sounds/theme.mp3')
start = time()

theme.play(loops=-1)
while running:
    clock.tick(30) 
    events = pygame.event.get()
    mouse_pos = pygame.mouse.get_pos()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        if game_over:
            loc_id = 0
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    if button_rect.collidepoint(mouse_pos):
                        go_to_location(0)

    if game_over:
        dial0 = dial1 = True
        PLAYER_START_POS_LOC0 = (250, PLAYER_X)
        screen.fill((5, 31, 31))
        pygame.draw.rect(screen, button_color, button_rect)
        screen.blit(button_text_surface, 
                    (button_rect.x + button_padding, button_rect.y + button_padding))
        
        game_over_font = pygame.font.Font(FONT_PATH, 75)
        game_over_text = game_over_font.render("GAME OVER", True, (200,0,0)) 
        game_over_text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 50))
        screen.blit(game_over_text, game_over_text_rect)
        pygame.display.flip()
        continue 

    keys = pygame.key.get_pressed()
    if loc_id == 3:
        handle_location_3(events, keys)
    elif loc_id == 4:
        handle_location_4(events, keys)
    elif loc_id == 5:
        handle_location_5(events, keys)
    elif loc_id == 6:
        handle_location_6(events, keys)
    elif loc_id == 0:
        handle_location_0(events, keys)
        dial0 = False
    elif loc_id == 1:
        PLAYER_START_POS_LOC0 = (SCREEN_WIDTH - 200, PLAYER_X)
        handle_location_1(events, keys)
        dial1 = False
    elif loc_id == 2:
        handle_location_2(events, keys)
    else:
        print("GOSHAERROR: Incorrect location id!")

    if is_inventory_visible:
        for slot in inventory_slots:
            slot.draw(screen)

    pygame.display.flip()

pygame.quit()
