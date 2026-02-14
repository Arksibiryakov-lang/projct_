import arcade
import random
import math

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Платформер с появляющимися монетками"
PLAYER_SCALE = 0.5
TILE_SCALE = 0.5
COIN_SCALE = 0.5
PLAYER_SPEED = 4
JUMP_SPEED = 5
GRAVITY = 0.1
COIN_SPAWN_RATE = 0.5
COIN_MAX_COUNT = 20
COIN_LIFETIME = 10


class Coin(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(":resources:images/items/coinGold.png", COIN_SCALE)
        self.center_x = x
        self.center_y = y
        self.spawn_time = 0
        self.flash_timer = 0
        self.flash_interval = 0.5
        self.lifetime = COIN_LIFETIME
        self.should_remove = False

    def update_coin(self, delta_time):
        self.spawn_time += delta_time
        self.flash_timer += delta_time
        if self.spawn_time > self.lifetime - 3:
            if self.flash_timer >= self.flash_interval:
                if self.alpha == 255:
                    self.alpha = 100
                else:
                    self.alpha = 255
                self.flash_timer = 0
        if self.spawn_time > self.lifetime:
            self.should_remove = True


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)

        self.player = None
        self.platforms = None
        self.coins = None
        self.enemies = None
        self.score = 0
        self.game_time = 0
        self.physics_engine = None
        self.coin_spawn_timer = 0
        self.coin_sound = None
        self.jump_sound = None
        self.particle_list = None

    def setup(self):
        self.player = arcade.SpriteList()
        self.platforms = arcade.SpriteList()
        self.coins = arcade.SpriteList()
        self.enemies = arcade.SpriteList()
        self.particle_list = arcade.SpriteList()
        player_sprite = arcade.Sprite(":resources:images/animated_characters/male_adventurer/maleAdventurer_idle.png",
                                      PLAYER_SCALE)
        player_sprite.center_x = 100
        player_sprite.center_y = 300
        self.player.append(player_sprite)
        for x in range(0, SCREEN_WIDTH + 64, 64):
            platform = arcade.Sprite(":resources:images/tiles/grassMid.png", TILE_SCALE)
            platform.center_x = x
            platform.center_y = 32
            self.platforms.append(platform)
        platforms_data = [
            (200, 150, 3, "box"),
            (400, 250, 4, "grass"),
            (600, 150, 2, "box"),
            (300, 350, 5, "grass"),
            (500, 450, 3, "box"),
            (100, 200, 2, "grass"),
            (700, 300, 4, "box"),
        ]
        for x, y, width, platform_type in platforms_data:
            texture_path = (":resources:images/"
                            "tiles/"
                            "boxCrate_double.png") if platform_type == "box" else (":resources"
                                                                                   ":images"
                                                                                   "/tiles"
                                                                                   "/grassMid.png")

            for i in range(width):
                platform = arcade.Sprite(texture_path, TILE_SCALE)
                platform.center_x = x + i * 64
                platform.center_y = y
                self.platforms.append(platform)
        for i in range(5):
            self.spawn_coin()
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            player_sprite,
            self.platforms,
            gravity_constant=GRAVITY
        )
        self.coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")
        self.score = 0
        self.game_time = 0
        self.coin_spawn_timer = 0
        arcade.set_background_color(arcade.color.SKY_BLUE)

    def spawn_coin(self):
        if len(self.coins) >= COIN_MAX_COUNT:
            return
        attempts = 0
        while attempts < 10:
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(100, SCREEN_HEIGHT - 50)
            coin_rect = arcade.Sprite(":resources:images/items/coinGold.png", COIN_SCALE)
            coin_rect.center_x = x
            coin_rect.center_y = y
            if not arcade.check_for_collision_with_list(coin_rect, self.platforms):
                coin = Coin(x, y)
                self.coins.append(coin)
                break
            attempts += 1

    def create_particles(self, x, y, count=8):
        for i in range(count):
            particle = arcade.SpriteCircle(5, arcade.color.YELLOW)
            particle.center_x = x
            particle.center_y = y
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5)
            particle.change_x = math.cos(angle) * speed
            particle.change_y = math.sin(angle) * speed
            particle.lifetime = random.uniform(0.5, 1.0)
            particle.spawn_time = self.game_time
            self.particle_list.append(particle)

    def on_draw(self):
        self.clear()
        self.platforms.draw()
        self.enemies.draw()
        self.coins.draw()
        self.particle_list.draw()
        self.player.draw()
        arcade.draw_text(f"Очки: {self.score}", 10, SCREEN_HEIGHT - 30,
                         arcade.color.WHITE, 20, bold=True)
        arcade.draw_text(f"Монеток: {len(self.coins)}/{COIN_MAX_COUNT}",
                         SCREEN_WIDTH - 200, SCREEN_HEIGHT - 30,
                         arcade.color.WHITE, 16)
        arcade.draw_text(f"Время: {int(self.game_time)}с",
                         SCREEN_WIDTH - 200, SCREEN_HEIGHT - 60,
                         arcade.color.WHITE, 16)
        arcade.draw_text("Стрелки: движение, Пробел: прыжок, R: рестарт",
                         10, SCREEN_HEIGHT - 60, arcade.color.WHITE, 14)
        arcade.draw_text("Собирай появляющиеся монетки!",
                         SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT - 90,
                         arcade.color.YELLOW, 16, bold=True)

    def on_key_press(self, key, modifiers):
        player_sprite = self.player[0]

        if key == arcade.key.UP or key == arcade.key.SPACE or key == arcade.key.W:
            if self.physics_engine.can_jump():
                player_sprite.change_y = JUMP_SPEED
                arcade.play_sound(self.jump_sound)
        elif key == arcade.key.LEFT or key == arcade.key.A:
            player_sprite.change_x = -PLAYER_SPEED
        elif key == arcade.key.RIGHT or key == arcade.key.D:
            player_sprite.change_x = PLAYER_SPEED
        elif key == arcade.key.R:
            self.setup()
        elif key == arcade.key.C:
            self.spawn_coin()

    def on_key_release(self, key, modifiers):
        player_sprite = self.player[0]
        if key in (arcade.key.LEFT, arcade.key.A) and player_sprite.change_x < 0:
            player_sprite.change_x = 0
        elif key in (arcade.key.RIGHT, arcade.key.D) and player_sprite.change_x > 0:
            player_sprite.change_x = 0

    def on_update(self, delta_time):
        self.physics_engine.update()
        self.coins.update(delta_time)
        self.particle_list.update(delta_time)
        self.player.update(delta_time)
        self.game_time += delta_time
        for coin in self.coins:
            coin.update(delta_time)
        player_sprite = self.player[0]
        coins_hit = arcade.check_for_collision_with_list(player_sprite, self.coins)
        for coin in coins_hit:
            coin.remove_from_sprite_lists()
            self.score += 10
            arcade.play_sound(self.coin_sound)
            self.create_particles(coin.center_x, coin.center_y)
        particles_to_remove = []
        for particle in self.particle_list:
            particle.center_x += particle.change_x
            particle.center_y += particle.change_y
            particle.change_y -= 0.5
            if self.game_time - particle.spawn_time > particle.lifetime:
                particles_to_remove.append(particle)
        for particle in particles_to_remove:
            particle.remove_from_sprite_lists()
        self.coin_spawn_timer += delta_time
        if self.coin_spawn_timer >= COIN_SPAWN_RATE:
            self.coin_spawn_timer = 0
            self.spawn_coin()
        if player_sprite.center_y < -100:
            player_sprite.center_x = 100
            player_sprite.center_y = 300
            self.score = max(0, self.score - 100)
        if int(self.game_time) % 5 == 0 and int(self.game_time) > 0:
            if random.random() < 0.3:
                self.spawn_coin()


def main():
    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
