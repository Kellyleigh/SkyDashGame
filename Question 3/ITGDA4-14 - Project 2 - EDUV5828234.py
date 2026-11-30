import pygame
import sys
import random
import time
import math

pygame.init()


# --- Screen setup ---
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Sky Dash")

clock = pygame.time.Clock()
FPS = 60


# --- Utility functions ---
def load_and_scale_image(path, size):
    """Load and scale an image with error handling"""
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)
    except pygame.error:
        print(f"Error loading image: {path}")
        
        # Create a fallback surface
        fallback = pygame.Surface(size, pygame.SRCALPHA)
        if "runner" in path:
            pygame.draw.rect(fallback, (255, 0, 0), (0, 0, size[0], size[1]))
        elif "drone" in path:
            pygame.draw.rect(fallback, (0, 0, 255), (0, 0, size[0], size[1]))
        elif "crate" in path:
            pygame.draw.rect(fallback, (139, 69, 19), (0, 0, size[0], size[1]))
        elif "vent" in path:
            pygame.draw.rect(fallback, (100, 100, 100), (0, 0, size[0], size[1]))
        elif "coin" in path:
            pygame.draw.circle(fallback, (255, 215, 0), (size[0]//2, size[1]//2), min(size)//2)
        return fallback
    

def create_collision_mask(image):
    return pygame.mask.from_surface(image)


# --- Start Screen Background ---
try:
    start_bg = pygame.image.load("start_bg.png").convert()
    start_bg = pygame.transform.scale(start_bg, (WIDTH, HEIGHT))
except pygame.error:
    start_bg = pygame.Surface((WIDTH, HEIGHT))
    start_bg.fill((0, 0, 0))
    pygame.draw.rect(start_bg, (50, 50, 150), (0, HEIGHT//2, WIDTH, HEIGHT//2))
    

# --- Fonts ---
font = pygame.font.SysFont("Arial", 36)
font_big = pygame.font.SysFont("Arial", 72)


# --- Ground ---
ground_height = 50


# --- Sounds ---
try:
    pygame.mixer.music.load("bg_music.mp3")
    pygame.mixer.music.play(-1)
    jump_sound = pygame.mixer.Sound("jump scream.mp3")
except pygame.error:
    print("Error loading sounds")


# --- Background ---
try:
    bg = pygame.image.load("skyline.png").convert()
    bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))
except pygame.error:
    bg = pygame.Surface((WIDTH, HEIGHT))
    bg.fill((135, 206, 235))  # Sky blue
    
    # Draw some simple clouds
    for i in range(5):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT//2)
        pygame.draw.circle(bg, (255, 255, 255), (x, y), 50)
        pygame.draw.circle(bg, (255, 255, 255), (x+40, y-20), 40)
        pygame.draw.circle(bg, (255, 255, 255), (x-40, y-10), 30)

bg_width = bg.get_width()
bg_x = 0


# --- Runner ---
runner_frames = [
    load_and_scale_image("runner1.png", (300, 500)),
    load_and_scale_image("runner2.png", (300, 500)),
    load_and_scale_image("runner3.png", (300, 500))
]
runner_masks = [create_collision_mask(frame) for frame in runner_frames]
runner_index = 0
runner_anim_speed = 0.15
runner_x = 100
offset = 10
runner_y = HEIGHT - runner_frames[0].get_height() - ground_height + offset
player_vel_y = 0
gravity = 0.4  
is_jumping = False
jump_power = -25


# --- Drone ---
drone_img = load_and_scale_image("drone.png", (250, 250))
drone_mask = create_collision_mask(drone_img)
drone_x = runner_x - 150
drone_y = runner_y - 20


# --- Obstacles ---
crate_img = load_and_scale_image("crate.png", (300, 300))
crate_mask = create_collision_mask(crate_img)
vent_img = load_and_scale_image("vent.png", (250, 250))
vent_mask = create_collision_mask(vent_img)
obstacles = []
SPAWN_OBSTACLE = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_OBSTACLE, 3000)


# --- Coins ---
coin_img = load_and_scale_image("coin.png", (100, 100))
coin_mask = create_collision_mask(coin_img)
coins = []
SPAWN_COIN = pygame.USEREVENT + 2
pygame.time.set_timer(SPAWN_COIN, 1500)


# --- Particle System ---
class ParticleSystem:
    def __init__(self):
        self.particles = []
    
    def add_particles(self, x, y, color, count=10, size_range=(2, 5), velocity_range=(-3, 3)):
        for _ in range(count):
            self.particles.append({
                'x': x, 'y': y,
                'vx': random.uniform(velocity_range[0], velocity_range[1]),
                'vy': random.uniform(velocity_range[0], velocity_range[1]),
                'color': color,
                'size': random.randint(size_range[0], size_range[1]),
                'life': random.randint(20, 40)
            })
    
    def update(self):
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
    
    def draw(self, screen):
        for p in self.particles:
            pygame.draw.circle(screen, p['color'], (int(p['x']), int(p['y'])), p['size'])

particles = ParticleSystem()


# --- Screen Shake Effect ---
class ScreenShake:
    def __init__(self):
        self.intensity = 0
        self.duration = 0
    
    def start(self, intensity=10, duration=20):
        self.intensity = intensity
        self.duration = duration
    
    def update(self):
        if self.duration > 0:
            self.duration -= 1
            return (random.randint(-self.intensity, self.intensity), 
                    random.randint(-self.intensity, self.intensity))
        return (0, 0)

screen_shake = ScreenShake()


# --- Score / Levels ---
score = 0
high_score = 0
level = 1
level_start_time = time.time()


# --- Pause / Caught ---
paused = False
caught = False


# --- Settings ---
settings = {
    "music_volume": 0.5,
    "sfx_volume": 0.7,
    "controls": {
        "jump": pygame.K_SPACE,
        "pause": pygame.K_ESCAPE,
        "restart": pygame.K_r
    }
}


# Apply volume settings
pygame.mixer.music.set_volume(settings["music_volume"])
jump_sound.set_volume(settings["sfx_volume"])


# --- Start Screen ---
def start_screen():
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_RETURN] or keys[pygame.K_KP_ENTER]:
            waiting = False
        if keys[pygame.K_F12]:
            pygame.quit()
            sys.exit()
        if keys[pygame.K_s]:
            settings_screen()
            return

        screen.blit(start_bg, (0, 0))
        title = font_big.render("SKY DASH", True, (0, 255, 255))
        msg = font.render("Press ENTER to Start", True, (255, 255, 255))
        settings_msg = font.render("Press S for Settings", True, (200, 200, 200))
        hs_text = font.render(f"High Score: {high_score}", True, (255, 215, 0))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 140))
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2))
        screen.blit(settings_msg, (WIDTH // 2 - settings_msg.get_width() // 2, HEIGHT // 2 + 40))
        screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT // 2 + 80))
        pygame.display.update()
        clock.tick(FPS)


# --- Settings Screen ---
def settings_screen():
    global settings
    
    selected_option = 0
    options = ["Music Volume", "SFX Volume", "Back"]
    adjusting = False
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_option = (selected_option - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_option = (selected_option + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    if options[selected_option] == "Back":
                        return
                    else:
                        adjusting = not adjusting
                elif event.key == pygame.K_ESCAPE:
                    if adjusting:
                        adjusting = False
                    else:
                        return

                
                # Adjust volume when adjusting
                if adjusting:
                    if event.key == pygame.K_LEFT:
                        if options[selected_option] == "Music Volume":
                            settings["music_volume"] = max(0, settings["music_volume"] - 0.1)
                            pygame.mixer.music.set_volume(settings["music_volume"])
                        elif options[selected_option] == "SFX Volume":
                            settings["sfx_volume"] = max(0, settings["sfx_volume"] - 0.1)
                            jump_sound.set_volume(settings["sfx_volume"])
                    elif event.key == pygame.K_RIGHT:
                        if options[selected_option] == "Music Volume":
                            settings["music_volume"] = min(1, settings["music_volume"] + 0.1)
                            pygame.mixer.music.set_volume(settings["music_volume"])
                        elif options[selected_option] == "SFX Volume":
                            settings["sfx_volume"] = min(1, settings["sfx_volume"] + 0.1)
                            jump_sound.set_volume(settings["sfx_volume"])

        screen.fill((0, 0, 50))
        title = font_big.render("SETTINGS", True, (0, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
        
        for i, option in enumerate(options):
            color = (255, 255, 0) if i == selected_option else (200, 200, 200)
            text = font.render(option, True, color)
            
            if option == "Music Volume":
                value_text = font.render(f"{int(settings['music_volume'] * 100)}%", True, color)
                text = font.render(f"Music Volume: {int(settings['music_volume'] * 100)}%", True, color)
            elif option == "SFX Volume":
                value_text = font.render(f"{int(settings['sfx_volume'] * 100)}%", True, color)
                text = font.render(f"SFX Volume: {int(settings['sfx_volume'] * 100)}%", True, color)
            else:
                value_text = None
            
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 250 + i * 60))
            
            if i == selected_option and adjusting:
                pygame.draw.rect(screen, (255, 255, 0), 
                                (WIDTH // 2 - text.get_width() // 2 - 10, 
                                 250 + i * 60 - 5, 
                                 text.get_width() + 20, 
                                 text.get_height() + 10), 2)
        
        help_text = font.render("Use UP/DOWN to navigate, ENTER to select, LEFT/RIGHT to adjust", True, (150, 150, 150))
        screen.blit(help_text, (WIDTH // 2 - help_text.get_width() // 2, HEIGHT - 100))
        
        pygame.display.update()
        clock.tick(FPS)


# --- Game Over Screen ---
def game_over_screen(final_score):
    global high_score
    if final_score > high_score:
        high_score = final_score

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:  # Restart
            waiting = False
            game_loop()
            return
        if keys[pygame.K_ESCAPE]:  # Quit
            pygame.quit()
            sys.exit()

        title = font_big.render("GAME OVER", True, (255, 0, 0))
        score_text = font.render(f"Final Score: {final_score}", True, (255, 255, 0))
        hs_text = font.render(f"High Score: {high_score}", True, (255, 215, 0))
        msg1 = font.render("Press R to Restart", True, (255, 255, 255))
        msg2 = font.render("Press ESC to Quit", True, (255, 255, 255))

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 160))
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(msg1, (WIDTH // 2 - msg1.get_width() // 2, HEIGHT // 2 + 60))
        screen.blit(msg2, (WIDTH // 2 - msg2.get_width() // 2, HEIGHT // 2 + 100))

        pygame.display.update()
        clock.tick(FPS)
        

# --- Update difficulty based on level ---
def update_difficulty(level):
    speed = 5 + min(level * 0.7, 10)  # Cap maximum speed
    obstacle_spawn_time = max(500, 3000 - (level - 1) * 250)
    coin_spawn_time = max(300, 1500 - (level - 1) * 120)
    
    return speed, obstacle_spawn_time, coin_spawn_time


# --- Game Loop with Levels & Difficulty ---
def game_loop():
    global runner_index, runner_y, player_vel_y, is_jumping, bg_x, score, paused, drone_x, drone_y, caught, level, level_start_time

    running = True
    score = 0
    obstacles.clear()
    coins.clear()
    caught = False
    runner_x_start = runner_x
    drone_x = runner_x - 150
    drone_y = runner_y - 20
    speed = 5
    level = 1
    level_start_time = time.time()
    obstacle_spawn_time = 3000
    coin_spawn_time = 1500

    
    # For delta time calculation
    last_time = time.time()

    
    # For coin collection effect
    coin_effect_timer = 0
    coin_effect_pos = (0, 0)

    while running:
        # Calculate delta time
        current_time = time.time()
        dt = (current_time - last_time) * 60  # Normalize to 60 FPS
        last_time = current_time

        
        # Apply screen shake if active
        shake_offset = screen_shake.update()


        # --- Level progression ---
        # Increase level every 30 seconds
        if current_time - level_start_time > 30:
            level += 1
            speed, obstacle_spawn_time, coin_spawn_time = update_difficulty(level)
            pygame.time.set_timer(SPAWN_OBSTACLE, int(obstacle_spawn_time))
            pygame.time.set_timer(SPAWN_COIN, int(coin_spawn_time))
            level_start_time = current_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


            # Spawn obstacles
            if event.type == SPAWN_OBSTACLE:
                min_distance = 800
                can_spawn = True
                for obs in obstacles:
                    if abs(obs["x"] - WIDTH) < min_distance:
                        can_spawn = False
                        break
                if can_spawn:
                    choice = random.choice(["crate", "vent"])
                    if choice == "crate":
                        obstacles.append({
                            "type": "crate",
                            "img": crate_img,
                            "mask": crate_mask,
                            "x": WIDTH,
                            "y": HEIGHT - ground_height - crate_img.get_height()
                        })
                    else:
                        obstacles.append({
                            "type": "vent",
                            "img": vent_img,
                            "mask": vent_mask,
                            "x": WIDTH,
                            "y": HEIGHT - ground_height - vent_img.get_height() - 20
                        })

                    
                # Increase number of obstacles based on level
                num_obstacles = min(level, 3)  # Max 3 obstacles at once
                if can_spawn and len(obstacles) < num_obstacles:
                    choice = random.choice(["crate", "vent"])
                    if choice == "crate":
                        obstacles.append({
                            "type": "crate",
                            "img": crate_img,
                            "mask": crate_mask,
                            "x": WIDTH,
                            "y": HEIGHT - ground_height - crate_img.get_height()
                        })
                    else:
                        obstacles.append({
                            "type": "vent",
                            "img": vent_img,
                            "mask": vent_mask,
                            "x": WIDTH,
                            "y": HEIGHT - ground_height - vent_img.get_height() - 20
                        })
                        
                        
            # Spawn coins
            if event.type == SPAWN_COIN:
                min_coin_y = HEIGHT - ground_height - 400
                max_coin_y = HEIGHT - ground_height - 200
                coin_y = random.randint(min_coin_y, max_coin_y)
                if not obstacles or abs(obstacles[-1]["x"] - WIDTH) > 250:
                    if random.random() < 0.6:
                        coins.append({"img": coin_img, "mask": coin_mask, "x": WIDTH, "y": coin_y})
                    else:
                        # Increase number of coins based on level
                        num_coins = random.randint(3, 3 + min(level, 3))  # More coins at higher levels
                        spacing = 120
                        for i in range(num_coins):
                            coins.append({"img": coin_img, "mask": coin_mask, "x": WIDTH + i * spacing, "y": coin_y})
                            

        # --- Input handling ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_F12]:
            pygame.quit()
            sys.exit()
        if keys[pygame.K_ESCAPE] and not paused and not caught:
            paused = True
            pygame.time.wait(300)
        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(150)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
            pause_text = font.render("PAUSED", True, (255, 255, 255))
            msg_resume = font.render("Press ENTER to Continue", True, (0, 255, 0))
            msg_exit = font.render("Press ESC to Quit", True, (255, 0, 0))
            screen.blit(pause_text, (WIDTH//2 - pause_text.get_width()//2, HEIGHT//2 - 100))
            screen.blit(msg_resume, (WIDTH//2 - msg_resume.get_width()//2, HEIGHT//2))
            screen.blit(msg_exit, (WIDTH//2 - msg_exit.get_width()//2, HEIGHT//2 + 60))
            pygame.display.update()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            keys = pygame.key.get_pressed()
            if keys[pygame.K_RETURN]:
                paused = False
                pygame.time.wait(300)
            elif keys[pygame.K_ESCAPE]:
                pygame.quit()
                sys.exit()
            clock.tick(FPS)
            continue

        if keys[pygame.K_SPACE] and not is_jumping and not caught:
            player_vel_y = jump_power
            is_jumping = True
            jump_sound.play()


        # --- Gravity ---
        if not caught:
            runner_y += player_vel_y * dt
            player_vel_y += gravity * dt
            if runner_y >= HEIGHT - runner_frames[0].get_height() - ground_height + offset:
                runner_y = HEIGHT - runner_frames[0].get_height() - ground_height + offset
                is_jumping = False
                player_vel_y = 0
                

        # Animate runner
        if not is_jumping:
            runner_index += runner_anim_speed * dt
            if runner_index >= len(runner_frames):
                runner_index = 0
        else:
            runner_index = 1
            

        # Background scrolling - speed increases with level
        bg_x -= (2 + (level * 0.2)) * dt
        if bg_x <= -bg_width:
            bg_x = 0
            

        # --- Draw everything ---
        screen.blit(bg, (bg_x + shake_offset[0], shake_offset[1]))
        screen.blit(bg, (bg_x + bg_width + shake_offset[0], shake_offset[1]))
        pygame.draw.rect(screen, (255, 255, 255), (0, HEIGHT - ground_height, WIDTH, ground_height))
        

        # Update and draw particles (only for coin effects)
        particles.update()
        particles.draw(screen)
        

        # Draw coin collection effect if active
        if coin_effect_timer > 0:
            coin_effect_timer -= 1
            size = 20 + (20 - coin_effect_timer)
            alpha = min(255, coin_effect_timer * 12)
            effect_surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(effect_surf, (255, 215, 0, alpha), (size, size), size)
            screen.blit(effect_surf, (coin_effect_pos[0] - size, coin_effect_pos[1] - size))
            

        # Drone movement
        if caught:
            if drone_x < runner_x:
                drone_x += 15 * dt
            if drone_x >= runner_x:
                pygame.time.wait(500)
                game_over_screen(score)
                return
        else:
            drone_x = runner_x - 150
        screen.blit(drone_img, (drone_x + shake_offset[0], drone_y + shake_offset[1]))


        # Runner
        runner_surface = runner_frames[int(runner_index)]
        current_runner_mask = runner_masks[int(runner_index)]  # Use the correct mask for current frame
        runner_rect = runner_surface.get_rect(topleft=(runner_x, runner_y))
        screen.blit(runner_surface, (runner_x + shake_offset[0], runner_y + shake_offset[1]))


        # Obstacles
        for obs in obstacles[:]:
            obs["x"] -= speed * dt
            obs_rect = obs["img"].get_rect(topleft=(obs["x"], obs["y"]))
            screen.blit(obs["img"], (obs["x"] + shake_offset[0], obs["y"] + shake_offset[1]))


            # Pixel-perfect collision
            offset_x = int(obs["x"] - runner_x)
            offset_y = int(obs["y"] - runner_y)

            if not caught and obs["type"] in ["crate", "vent"]:
                if current_runner_mask.overlap(obs["mask"], (offset_x, offset_y)):
                    caught = True
                    player_vel_y = 0
                    screen_shake.start(10, 30)
                    particles.add_particles(runner_x + 150, runner_y + 200, (255, 0, 0), 20)


            # Remove off-screen obstacles
            if obs["x"] < -obs["img"].get_width():
                obstacles.remove(obs)


        # Coins
        for coin in coins[:]:
            coin["x"] -= speed * dt
            coin_rect = coin["img"].get_rect(topleft=(coin["x"], coin["y"]))
            screen.blit(coin["img"], (coin["x"] + shake_offset[0], coin["y"] + shake_offset[1]))

            
            # Pixel-perfect collision for coins
            offset_x = int(coin["x"] - runner_x)
            offset_y = int(coin["y"] - runner_y)
            
            if current_runner_mask.overlap(coin["mask"], (offset_x, offset_y)):
                score += 100
                coins.remove(coin)
                coin_effect_timer = 20
                coin_effect_pos = (coin["x"] + coin_img.get_width() // 2, coin["y"] + coin_img.get_height() // 2)
                particles.add_particles(coin_effect_pos[0], coin_effect_pos[1], (255, 215, 0), 10)
            
            elif coin["x"] < -coin["img"].get_width():
                coins.remove(coin)


        # Difficulty - speed increases with level
        speed = 5 + score // 1000 + (level * 0.5)
        score += 1


        # Score display
        score_text = font.render(f"Score: {score}", True, (255, 255, 0))
        hs_text = font.render(f"High Score: {high_score}", True, (255, 215, 0))
        level_text = font.render(f"Level: {level}", True, (0, 255, 0))
        screen.blit(score_text, (20, 20))
        screen.blit(hs_text, (20, 60))
        screen.blit(level_text, (20, 100))

        pygame.display.update()
        clock.tick(FPS)


# --- Run game ---
start_screen()
game_loop()
pygame.quit()
sys.exit()
