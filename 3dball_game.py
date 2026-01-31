from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random

# Initialize the Ursina app
app = Ursina(title="3D Ball Game - Navigate the Roads", borderless=False)
camera.position = (0, 10, -20)

# Game variables
score = 0
level = 1
game_over = False
ball_speed = 15
collectibles_collected = 0

class Ball(Entity):
    """Main player-controlled ball"""
    def __init__(self, **kwargs):
        super().__init__(
            model='sphere',
            scale=0.5,
            color=color.red,
            collider='sphere',
            position=(0, 2, 0),
            **kwargs
        )
        self.velocity = Vec3(0, 0, 0)
        self.grounded = False
        self.gravity = 0.25
        self.bounce = 0.3
        
    def update(self):
        global score, game_over
        
        # Apply gravity
        self.velocity.y -= self.gravity
        
        # Player input
        move_direction = Vec3(0, 0, 0)
        if held_keys['w'] or held_keys['up arrow']:
            move_direction.z += 1
        if held_keys['s'] or held_keys['down arrow']:
            move_direction.z -= 1
        if held_keys['a'] or held_keys['left arrow']:
            move_direction.x -= 1
        if held_keys['d'] or held_keys['right arrow']:
            move_direction.x += 1
            
        # Normalize and apply speed
        if move_direction.length() > 0:
            move_direction = normalize(move_direction)
            self.velocity.x = move_direction.x * ball_speed
            self.velocity.z = move_direction.z * ball_speed
        else:
            self.velocity.x *= 0.9
            self.velocity.z *= 0.9
        
        # Apply velocity
        self.position += self.velocity
        
        # Collision detection with ground
        hit_info = raycast(self.position, (0, -1, 0), distance=0.6)
        if hit_info.hit:
            self.velocity.y = 0
            self.grounded = True
        else:
            self.grounded = False
        
        # Reset if ball falls off world
        if self.position.y < -20:
            self.position = Vec3(0, 2, 0)
            self.velocity = Vec3(0, 0, 0)
            score = max(0, score - 10)
        
        # Update camera to follow ball
        camera.position = self.position + Vec3(0, 8, -15)

class Road(Entity):
    """Platform/road block"""
    def __init__(self, position, size=(5, 0.5, 10), color_val=color.gray, **kwargs):
        super().__init__(
            model='box',
            scale=size,
            color=color_val,
            collider='box',
            position=position,
            **kwargs
        )

class Obstacle(Entity):
    """Rotating obstacle to avoid"""
    def __init__(self, position, **kwargs):
        super().__init__(
            model='box',
            scale=(2, 2, 2),
            color=color.orange,
            collider='box',
            position=position,
            **kwargs
        )
        self.rotation_speed = 5
        
    def update(self):
        self.rotation_y += self.rotation_speed

class Collectible(Entity):
    """Item to collect for points"""
    def __init__(self, position, **kwargs):
        super().__init__(
            model='sphere',
            scale=0.3,
            color=color.yellow,
            collider='sphere',
            position=position,
            **kwargs
        )
        self.bob_height = position.y
        self.bob_amount = 0.5
        self.bob_speed = 0.05
        
    def update(self):
        self.position.y = self.bob_height + sin(time.time() * self.bob_speed * 60) * self.bob_amount

class Portal(Entity):
    """Portal to next level"""
    def __init__(self, position, **kwargs):
        super().__init__(
            model='sphere',
            scale=1,
            color=color.cyan,
            collider='sphere',
            position=position,
            **kwargs
        )
        self.rotation_speed = 3
        
    def update(self):
        self.rotation += Vec3(self.rotation_speed, self.rotation_speed * 1.5, self.rotation_speed)

def create_level(level_num):
    """Create different levels with increasing difficulty"""
    global collectibles
    collectibles = []
    
    # Main starting road
    Road(position=(0, 0, 0), size=(6, 0.5, 20), color_val=color.gray)
    
    if level_num == 1:
        # Level 1: Simple path with collectibles
        Road(position=(8, 0, 15), size=(6, 0.5, 15), color_val=color.light_gray)
        Road(position=(-8, 0, 35), size=(6, 0.5, 15), color_val=color.light_gray)
        Road(position=(0, 0, 55), size=(6, 0.5, 10), color_val=color.light_gray)
        
        # Add collectibles
        for i in range(5):
            collectibles.append(Collectible(position=(random.uniform(-2, 2), 2, i * 8 + 5)))
        
        # Add obstacle
        Obstacle(position=(8, 2, 25))
        
        # Portal to next level
        Portal(position=(0, 2, 65))
        
    elif level_num == 2:
        # Level 2: More complex with curves
        Road(position=(0, 0, 20), size=(5, 0.5, 15), color_val=color.light_gray)
        Road(position=(-10, 0, 35), size=(5, 0.5, 15), color_val=color.light_gray)
        Road(position=(0, 0, 50), size=(5, 0.5, 15), color_val=color.light_gray)
        Road(position=(10, 0, 65), size=(5, 0.5, 15), color_val=color.light_gray)
        Road(position=(0, 0, 80), size=(5, 0.5, 10), color_val=color.light_gray)
        
        # Add collectibles
        for i in range(7):
            collectibles.append(Collectible(position=(random.uniform(-3, 3), 2, i * 10 + 5)))
        
        # Add obstacles
        Obstacle(position=(-10, 2, 40))
        Obstacle(position=(10, 2, 70))
        
        # Portal to next level
        Portal(position=(0, 2, 90))
        
    elif level_num == 3:
        # Level 3: Advanced - narrow roads with jumps
        Road(position=(0, 0, 20), size=(4, 0.5, 15), color_val=color.light_gray)
        Road(position=(12, 0.5, 35), size=(4, 0.5, 15), color_val=color.light_gray)
        Road(position=(-12, 1, 50), size=(4, 0.5, 15), color_val=color.light_gray)
        Road(position=(0, 1.5, 65), size=(4, 0.5, 10), color_val=color.light_gray)
        Road(position=(0, 2, 80), size=(6, 0.5, 15), color_val=color.gold)
        
        # Add collectibles
        for i in range(10):
            collectibles.append(Collectible(position=(random.uniform(-2.5, 2.5), 2.5, i * 8 + 5)))
        
        # Add obstacles
        for i in range(3):
            Obstacle(position=(random.uniform(-8, 8), 2, 25 + i * 15))
        
        # Portal to next level
        Portal(position=(0, 3, 92))

def check_collectible_collision():
    """Check if ball collects items"""
    global score, collectibles_collected
    for collectible in collectibles[:]:
        distance = distance_between(ball.position, collectible.position)
        if distance < 0.8:
            score += 10
            collectibles_collected += 1
            destroy(collectible)
            collectibles.remove(collectible)

def check_portal_collision():
    """Check if ball reaches portal"""
    global level, score
    portal = scene.entities.get('portal', None)
    if portal:
        distance = distance_between(ball.position, portal.position)
        if distance < 1.5:
            level += 1
            score += 100
            reset_level()

def distance_between(pos1, pos2):
    """Calculate distance between two positions"""
    return (pos1 - pos2).length()

def reset_level():
    """Clear current level and create new one"""
    # Destroy all entities except camera
    for entity in list(scene.entities):
        if entity not in [camera, ball]:
            destroy(entity)
    
    ball.position = Vec3(0, 2, 0)
    ball.velocity = Vec3(0, 0, 0)
    create_level(level)

# Create ball
ball = Ball()

# Create initial level
collectibles = []
create_level(level)

# Text UI for score and level
def update():
    global score, game_over
    
    # Collision detection with obstacles
    for entity in scene.entities:
        if isinstance(entity, Obstacle):
            distance = distance_between(ball.position, entity.position)
            if distance < 1.2:
                score = max(0, score - 5)
                ball.position = Vec3(0, 2, 0)
                ball.velocity = Vec3(0, 0, 0)
    
    # Check collectible collisions
    check_collectible_collision()
    
    # Check portal collision
    check_portal_collision()
    
    # Update UI text
    info_text.text = f"Level: {level} | Score: {score} | Collected: {collectibles_collected}"
    
    # Reset game with R key
    if held_keys['r']:
        ball.position = Vec3(0, 2, 0)
        ball.velocity = Vec3(0, 0, 0)
        score = 0
        level = 1
        collectibles_collected = 0
        reset_level()

# Create UI
info_text = Text(
    text="Level: 1 | Score: 0 | Collected: 0",
    origin=(0, 0.5),
    position=(-0.4, 0.45),
    scale=1,
    background=True
)

instructions_text = Text(
    text="WASD/Arrows: Move | R: Restart | ESC: Quit",
    origin=(0, 0.5),
    position=(0, 0.4),
    scale=0.8,
    color=color.light_gray
)

# Run the game
app.run()
