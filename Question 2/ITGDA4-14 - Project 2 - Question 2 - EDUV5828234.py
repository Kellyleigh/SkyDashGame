import pygame
import sys
import random

"""
ITGDA4-14 – Project 2 – Question 2 – EDUV5828234
Sky Dash (Base Implementation)

What this version demonstrates (as required by Q2):
- Environment rendering (scrolling skyline + ground)
- Player sprite animation (runner)
- Enemy sprite (drone) following the player
- Obstacle sprites moving across the screen
- Background music + jump sound
- Basic input (SPACE to jump, ESC to quit)
- Fullscreen display
No scoring, menus, levels, coins, particles, or settings (these are for Q3).
"""

# ---------------------- Helper utilities ----------------------
def safe_load_image(path, size=None, fallback_shape="rect", fallback_color=(200, 200, 200)):
    """Load an image (with alpha) and optionally scale it. If missing, draw a simple fallback surface."""
    try:
        img = pygame.image.load(path).convert_alpha()
        if size:
            img = pygame.transform.scale(img, size)
        return img
    except Exception:
        w, h = (size if size else (120, 120))
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        if fallback_shape == "rect":
            pygame.draw.rect(surf, fallback_color, (0, 0, w, h))
        elif fallback_shape == "circle":
            pygame.draw.circle(surf, fallback_color, (w // 2, h // 2), min(w, h) // 2)
        return surf

def safe_load_music(music_path):
    """Try to load and play background music, ignore if unavailable."""
    try:
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.play(-1)
    except Exception:
        pass

def safe_load_sound(sound_path):
    """Try to load a sound; return a dummy object with play() no-op if missing."""
    class _NoSound:
        def play(self): 
            pass
    try:
        return pygame.mixer.Sound(sound_path)
    except Exception:
        return _NoSound()

# ---------------------- Init ----------------------
pygame.init()
try:
    pygame.mixer.init()
except Exception:
    pass

# Fullscreen window
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Sky Dash – Q2 (Base)")

clock = pygame.time.Clock()
FPS = 60

# ---------------------- Assets ----------------------
# Background (scrolling)
bg = safe_load_image("skyline.png", size=(WIDTH, HEIGHT))
bg_width = bg.get_width()
bg_x = 0

# Ground
GROUND_H = 50

# Player (runner) – 3 frames, scaled reasonably for any screen
runner_frames = [
    safe_load_image("runner1.png", size=(int(WIDTH*0.13), int(HEIGHT*0.35)), fallback_color=(230,70,70)),
    safe_load_image("runner2.png", size=(int(WIDTH*0.13), int(HEIGHT*0.35)), fallback_color=(230,70,70)),
    safe_load_image("runner3.png", size=(int(WIDTH*0.13), int(HEIGHT*0.35)), fallback_color=(230,70,70)),
]
runner_index = 0.0
runner_anim_speed = 0.15
runner_x = int(WIDTH * 0.12)
runner_y = HEIGHT - GROUND_H - runner_frames[0].get_height() + 10
vel_y = 0.0
GRAVITY = 0.4
JUMP_STRENGTH = -12
is_jumping = False

# Drone (enemy follower)
drone_img = safe_load_image("drone.png", size=(int(WIDTH*0.12), int(WIDTH*0.12)), fallback_color=(70,130,230))
drone_x = runner_x - int(WIDTH*0.08)
drone_y = runner_y - int(HEIGHT*0.03)

# Obstacles
crate_img = safe_load_image("crate.png", size=(int(WIDTH*0.09), int(WIDTH*0.09)), fallback_color=(160,110,60))
vent_img  = safe_load_image("vent.png",  size=(int(WIDTH*0.08), int(WIDTH*0.08)), fallback_color=(140,140,140))
obstacles = []
SPAWN_OBS = pygame.USEREVENT + 1
pygame.time.set_timer(SPAWN_OBS, 2400)  # about every 2.4 seconds
OBSTACLE_SPEED = 6

# Audio
safe_load_music("bg_music.mp3")
jump_sound = safe_load_sound("jump scream.mp3")

# Fonts (for small on-screen hints)
font = pygame.font.SysFont("Arial", 28)

# ---------------------- Game Loop ----------------------
running = True
while running:
    # --- Events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == SPAWN_OBS:
            kind = random.choice(["crate", "vent"])
            if kind == "crate":
                img = crate_img
                y = HEIGHT - GROUND_H - img.get_height()
            else:
                img = vent_img
                # slightly raised vent
                y = HEIGHT - GROUND_H - img.get_height() - int(HEIGHT*0.02)
            obstacles.append({"img": img, "x": WIDTH, "y": y})

    # --- Input ---
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        running = False
    if keys[pygame.K_SPACE] and not is_jumping:
        vel_y = JUMP_STRENGTH
        is_jumping = True
        jump_sound.play()

    # --- Update physics ---
    runner_y += vel_y
    vel_y += GRAVITY
    floor_y = HEIGHT - GROUND_H - runner_frames[0].get_height() + 10
    if runner_y >= floor_y:
        runner_y = floor_y
        is_jumping = False
        vel_y = 0

    # Animate runner
    if not is_jumping:
        runner_index = (runner_index + runner_anim_speed) % len(runner_frames)
    else:
        # keep a mid-air frame for simplicity
        runner_index = 1

    # Move obstacles
    for obs in obstacles[:]:
        obs["x"] -= OBSTACLE_SPEED
        if obs["x"] < -obs["img"].get_width():
            obstacles.remove(obs)

    # Drone follows runner loosely
    drone_x = runner_x - int(WIDTH*0.08)
    drone_y = runner_y - int(HEIGHT*0.03)

    # Scroll background
    bg_x -= 2
    if bg_x <= -bg_width:
        bg_x = 0

    # --- Draw ---
    screen.blit(bg, (bg_x, 0))
    screen.blit(bg, (bg_x + bg_width, 0))
    pygame.draw.rect(screen, (245, 245, 245), (0, HEIGHT - GROUND_H, WIDTH, GROUND_H))

    # Draw drone (behind runner)
    screen.blit(drone_img, (drone_x, drone_y))

    # Draw runner
    runner_surf = runner_frames[int(runner_index)]
    screen.blit(runner_surf, (runner_x, runner_y))

    # Draw obstacles
    for obs in obstacles:
        screen.blit(obs["img"], (obs["x"], obs["y"]))

    # On-screen hint
    hint = font.render("SPACE: Jump   ESC: Quit", True, (255, 255, 0))
    screen.blit(hint, (20, 20))

    pygame.display.update()
    clock.tick(FPS)

pygame.quit()
sys.exit()
