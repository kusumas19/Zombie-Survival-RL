
import random

class ZombieSurvivalEnv:
    def __init__(self, difficulty="medium"):
        self.size = 10
        self.difficulty = difficulty.lower()

        # Difficulty settings
        settings = {
            "easy": {
                "zombies": 2,
                "zombie_speed": 3,
                "damage": 10
            },
            "medium": {
                "zombies": 3,
                "zombie_speed": 2,
                "damage": 20
            },
            "hard": {
                "zombies": 4,
                "zombie_speed": 1,
                "damage": 30
            }
        }

        if self.difficulty not in settings:
            self.difficulty = "medium"

        self.settings = settings[self.difficulty]
        self.max_steps = 200
        self.reset()

    def random_position(self, avoid=None):
        avoid = avoid or []

        while True:
            position = (
                random.randint(0, self.size - 1),
                random.randint(0, self.size - 1)
            )

            if position not in avoid:
                return position

    def reset(self):
        self.player = (5, 5)
        self.health = 100
        self.steps = 0
        self.supplies_collected = 0
        self.total_reward = 0

        self.zombies = []

        for _ in range(self.settings["zombies"]):
            position = self.random_position(
                avoid=[self.player] + self.zombies
            )
            self.zombies.append(position)

        self.supplies = []

        for _ in range(3):
            position = self.random_position(
                avoid=[self.player] + self.zombies + self.supplies
            )
            self.supplies.append(position)

        return self.get_state()

    def get_direction(self, target):
        px, py = self.player
        tx, ty = target

        dx = tx - px
        dy = ty - py

        if abs(dx) > abs(dy):
            return 3 if dx > 0 else 2
        elif abs(dy) > 0:
            return 1 if dy > 0 else 0

        return 4

    def get_distance_bucket(self, target):
        px, py = self.player
        tx, ty = target

        distance = abs(px - tx) + abs(py - ty)

        if distance <= 2:
            return 0
        elif distance <= 5:
            return 1
        return 2

    def get_state(self):
        nearest_zombie = min(
            self.zombies,
            key=lambda z: abs(z[0] - self.player[0])
            + abs(z[1] - self.player[1])
        )

        nearest_supply = min(
            self.supplies,
            key=lambda s: abs(s[0] - self.player[0])
            + abs(s[1] - self.player[1])
        )

        zombie_direction = self.get_direction(nearest_zombie)
        zombie_distance = self.get_distance_bucket(nearest_zombie)

        supply_direction = self.get_direction(nearest_supply)
        supply_distance = self.get_distance_bucket(nearest_supply)

        health_bucket = min(self.health // 25, 3)

        return (
            zombie_direction,
            zombie_distance,
            supply_direction,
            supply_distance,
            health_bucket
        )

    def move_zombies(self):
        new_positions = []

        for zombie in self.zombies:
            zx, zy = zombie
            px, py = self.player

            dx = px - zx
            dy = py - zy

            # Zombies chase the survivor
            if abs(dx) >= abs(dy):
                if dx != 0:
                    zx += 1 if dx > 0 else -1
                elif dy != 0:
                    zy += 1 if dy > 0 else -1
            else:
                if dy != 0:
                    zy += 1 if dy > 0 else -1
                elif dx != 0:
                    zx += 1 if dx > 0 else -1

            zx = max(0, min(self.size - 1, zx))
            zy = max(0, min(self.size - 1, zy))

            new_positions.append((zx, zy))

        self.zombies = new_positions

    def step(self, action):
        self.steps += 1
        reward = -0.1

        x, y = self.player

        # Actions: 0 Up, 1 Down, 2 Left, 3 Right, 4 Stay
        if action == 0:
            y -= 1
        elif action == 1:
            y += 1
        elif action == 2:
            x -= 1
        elif action == 3:
            x += 1

        # Keep player inside the arena
        x = max(0, min(self.size - 1, x))
        y = max(0, min(self.size - 1, y))

        self.player = (x, y)

        # Collect supplies
        if self.player in self.supplies:
            self.supplies.remove(self.player)
            self.health = min(100, self.health + 25)
            self.supplies_collected += 1
            reward += 15

        # Respawn supplies when all are collected
        if len(self.supplies) == 0:
            for _ in range(3):
                position = self.random_position(
                    avoid=[self.player] + self.zombies + self.supplies
                )
                self.supplies.append(position)

        # Zombies move according to difficulty
        if self.steps % self.settings["zombie_speed"] == 0:
            self.move_zombies()

        # Check zombie collisions
        if self.player in self.zombies:
            self.health -= self.settings["damage"]
            reward -= 10

        done = False

        if self.health <= 0:
            self.health = 0
            reward -= 30
            done = True

        elif self.steps >= self.max_steps:
            reward += 15
            done = True

        self.total_reward += reward

        return self.get_state(), reward, done
