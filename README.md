# ☁️ Sky Dash – 2D Endless Runner Game

A 2D endless runner game developed in **Python using Pygame**. Sky Dash challenges players to navigate an obstacle-filled environment, collect coins, avoid collisions and achieve the highest possible score.

The project demonstrates the development of a simple game into a more advanced interactive experience, incorporating sprite animation, collision detection, game physics, sound effects, difficulty progression and user interface elements.

---

## 🎮 Project Overview

Sky Dash is a side-scrolling endless runner game in which the player controls a running character who must jump over obstacles while collecting coins.

The project was developed in two stages:

- **Question 2 – Base Implementation:** Establishes the core gameplay mechanics, including player movement, animation, scrolling backgrounds, obstacles and audio.
- **Question 3 – Enhanced Implementation:** Expands the game with additional gameplay features, visual effects, scoring, difficulty progression and interactive menus.

## ✨ Features

### Core Gameplay
- Animated player character with multiple running frames.
- Jump mechanics using gravity and vertical velocity.
- Scrolling background environment.
- Moving obstacles, including crates and vents.
- Drone character that follows the player.
- Background music and jump sound effects.
- Fullscreen gameplay.

### Enhanced Gameplay (Question 3)
- Interactive start screen.
- Settings menu with adjustable music and sound-effect volume.
- Collectible coins.
- Score tracking and high-score tracking.
- Progressive difficulty and level system.
- Increasing obstacle and coin spawn rates.
- Pixel-perfect collision detection using Pygame masks.
- Particle effects when collecting coins or colliding with obstacles.
- Screen shake effects.
- Pause functionality.
- Game-over screen with restart functionality.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pygame | Game development, graphics, input and audio |
| Random | Randomised obstacle and coin spawning |
| Time | Game timing and level progression |
| Math | Mathematical operations |

## 📂 Project Structure

```text
SkyDashGame/
│
├── Question 2/
│   └── ITGDA4-14 – Project 2 – Question 2 – EDUV5828234.py
│
├── Question 3/
│   └── ITGDA4-14 – Project 2 – EDUV5828234.py
│
├── .gitattributes
├── ITGDA4-14 – Project 2 – Online – EDUV5828234.pdf
└── README.md
```

**Note:** The Python scripts reference external image and audio assets. These include:

- `skyline.png`
- `start_bg.png`
- `runner1.png`, `runner2.png`, `runner3.png`
- `drone.png`
- `crate.png`
- `vent.png`
- `coin.png`
- `bg_music.mp3`
- `jump scream.mp3`

Place the required assets in the same working directory as the Python script being executed.

## 🚀 Getting Started

### Prerequisites

Before running the game, ensure that you have:

- Python 3 installed.
- pip (Python package manager).
- Pygame.
- A computer capable of running a fullscreen Pygame application.

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/Kellyleigh/SkyDashGame.git
```

**2. Navigate to the project directory**

```bash
cd SkyDashGame
```

**3. Install Pygame**

```bash
pip install pygame
```

### Running the Game

The repository contains two implementations.

**Base Implementation – Question 2**

Navigate to the Question 2 folder and run:

```bash
python "ITGDA4-14 – Project 2 – Question 2 – EDUV5828234.py"
```

**Enhanced Implementation – Question 3**

Navigate to the Question 3 folder and run:

```bash
python "ITGDA4-14 – Project 2 – EDUV5828234.py"
```

Run the commands from the respective folders so that the game can locate its image and audio assets.

## 🕹️ Controls

| Key | Action |
|---|---|
| SPACE | Jump |
| ENTER | Start game / Resume |
| ESC | Pause or quit, depending on the screen |
| S | Open settings from the start screen |
| R | Restart after game over |
| UP / DOWN | Navigate settings |
| LEFT / RIGHT | Adjust volume in settings |
| F12 | Exit the application |

## 📈 Game Mechanics

### Jumping and Physics

The player uses vertical velocity and gravity to jump over obstacles. The game continuously updates the player's position to create realistic jumping movement.

### Collision Detection

The enhanced implementation uses Pygame masks to perform pixel-perfect collision detection between the player, obstacles and collectible coins.

### Scoring System

Players earn points by surviving and collecting coins. Each collected coin awards 100 points, while the score also increases during gameplay.

### Difficulty Progression

The game becomes progressively more challenging as levels increase. Obstacle speed and spawn intervals are adjusted to increase difficulty.

### Visual Effects

Particle systems and screen shake effects provide additional visual feedback during important gameplay events.

## 🧠 Skills Demonstrated

This project demonstrates practical experience with:

- Python programming and object-oriented concepts.
- Game loops and event handling.
- 2D game development using Pygame.
- Sprite animation and image manipulation.
- Game physics and movement calculations.
- Collision detection and Pygame masks.
- Randomised game mechanics.
- Audio integration and volume control.
- User interface and menu development.
- Scoring systems and difficulty progression.
- Particle systems and visual effects.
- Debugging and handling missing resources.

## 🔮 Future Improvements

Potential enhancements for future development include:

- Persistent high-score storage.
- Additional playable characters and animations.
- More obstacle types and environments.
- Additional power-ups and collectible items.
- Improved game balancing and difficulty settings.
- More advanced menu animations.
- Improved code organisation and modularity.
- Additional sound effects and background music options.

## 👩‍💻 Author

**Kelly-Leigh England(Fourie)**

GitHub: [@Kellyleigh](https://github.com/Kellyleigh)

---

*Developed as part of a Python and Pygame development project.*
