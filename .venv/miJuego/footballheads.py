import arcade
import random
import math

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 720
SCREEN_TITLE = "Football Heads Arcade"

PLAYER_SCALE = 0.10
BALL_SCALE = 0.05
BACKGROUND_SCALE = 0.55

PLAYER_MOVE_SPEED = 4.5
PLAYER_AIR_DAMPING = 0.92
PLAYER_GROUND_DAMPING = 0.75
PLAYER_JUMP_SPEED = 12.0
GRAVITY = 0.6

BALL_FRICTION = 0.996
BALL_BOUNCE_DAMPING = 0.72
BALL_MAX_SPEED = 30

GROUND_Y = 120

GOAL_TOP = GROUND_Y + 140
GOAL_BOTTOM = GROUND_Y + 20
GOAL_LEFT_X = 0 + 20
GOAL_RIGHT_X = SCREEN_WIDTH - 20

BACKGROUND_PATH = "Proyecto_Infografia/miJuego/images/field.png"
PLAYER1_PATH = "Proyecto_Infografia/miJuego/images/player2.png"
PLAYER2_PATH = "Proyecto_Infografia/miJuego/images/player1.png"
BALL_PATH = "Proyecto_Infografia/miJuego/images/ball.png"


class Player(arcade.Sprite):
    def __init__(self, image_path, scale):
        super().__init__(image_path, scale=scale)
        self.on_ground = True
        self.facing = 1 
        self.kick_pressed = False
        self.kick_cooldown = 0.0

    def apply_gravity(self):
        if not self.on_ground:
            self.change_y -= GRAVITY

    def update_physics(self):
        self.apply_gravity()

        self.center_x += self.change_x
        self.center_y += self.change_y

        if self.left < 10:
            self.left = 10
            self.change_x = 0
        if self.right > SCREEN_WIDTH - 10:
            self.right = SCREEN_WIDTH - 10
            self.change_x = 0

        if self.center_y <= GROUND_Y:
            self.center_y = GROUND_Y
            self.change_y = 0
            self.on_ground = True
        else:
            self.on_ground = False

        if self.on_ground:
            self.change_x *= PLAYER_GROUND_DAMPING
            if abs(self.change_x) < 0.2:
                self.change_x = 0
        else:
            self.change_x *= PLAYER_AIR_DAMPING

        if self.kick_cooldown > 0:
            self.kick_cooldown -= 1/60


class FootballHeads(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)

        self.background_list = arcade.SpriteList()
        self.players_list = arcade.SpriteList()
        self.ball_list = arcade.SpriteList()

        try:
            self.background = arcade.Sprite(BACKGROUND_PATH, scale=BACKGROUND_SCALE)
        except Exception as e:
            print("Error cargando fondo:", e)
            raise
        self.background.center_x = SCREEN_WIDTH // 2
        self.background.center_y = SCREEN_HEIGHT // 2
        self.background_list.append(self.background)

        try:
            self.player1 = Player(PLAYER1_PATH, scale=PLAYER_SCALE)
            self.player2 = Player(PLAYER2_PATH, scale=PLAYER_SCALE)
            self.ball = arcade.Sprite(BALL_PATH, scale=BALL_SCALE)
        except Exception as e:
            print("Error cargando sprites (revisa rutas):", e)
            raise

        self.player1.center_x = 110
        self.player1.center_y = GROUND_Y
        self.players_list.append(self.player1)

        self.player2.center_x = SCREEN_WIDTH - 110
        self.player2.center_y = GROUND_Y
        self.players_list.append(self.player2)

        self.reset_ball()
        self.ball_list.append(self.ball)

        self.keys_pressed = set()
        self.score_left = 0
        self.score_right = 0
        self.goal_timer = 0.0
        self.goal_text = ""

        self._last_exception_text = None

    def reset_positions_after_goal(self, scoring_side=None):
        self.player1.center_x = 110
        self.player1.center_y = GROUND_Y
        self.player1.change_x = 0
        self.player1.change_y = 0
        self.player2.center_x = SCREEN_WIDTH - 110
        self.player2.center_y = GROUND_Y
        self.player2.change_x = 0
        self.player2.change_y = 0
        self.reset_ball(to_left=(scoring_side == "right"))

    def reset_ball(self, to_left=False):
        self.ball.center_x = SCREEN_WIDTH // 2
        self.ball.center_y = GROUND_Y + 80
        h = BALL_MAX_SPEED * 0.25
        if to_left:
            self.ball.change_x = -h
        else:
            self.ball.change_x = h if random.random() > 0.5 else -h
        self.ball.change_y = 6 + random.random() * 4

    def on_draw(self):
        try:
            self.clear()
            self.background_list.draw()
            self.players_list.draw()
            self.ball_list.draw()

            score_str = f"{self.score_left}  -  {self.score_right}"
            arcade.draw_text(score_str, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50,
                             arcade.color.WHITE, font_size=36, anchor_x="center")

            if self.goal_timer > 0:
                arcade.draw_text(self.goal_text, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100,
                                 arcade.color.YELLOW, font_size=48, anchor_x="center")

            if self._last_exception_text:
                y = SCREEN_HEIGHT // 2 - 20
                for line in self._last_exception_text.splitlines()[:10]:
                    arcade.draw_text(line, 10, y, arcade.color.RED, 12)
                    y -= 14

        except Exception as e:
            err = str(e)
            print("Exception en on_draw:", err)
            self._last_exception_text = err

    def on_update(self, delta_time):
        try:
            if arcade.key.A in self.keys_pressed:
                self.player1.change_x = max(self.player1.change_x - 0.9, -PLAYER_MOVE_SPEED)
                self.player1.facing = -1
            if arcade.key.D in self.keys_pressed:
                self.player1.change_x = min(self.player1.change_x + 0.9, PLAYER_MOVE_SPEED)
                self.player1.facing = 1
            if arcade.key.W in self.keys_pressed and self.player1.on_ground:
                self.player1.change_y = PLAYER_JUMP_SPEED
                self.player1.on_ground = False

            if arcade.key.LEFT in self.keys_pressed:
                self.player2.change_x = max(self.player2.change_x - 0.9, -PLAYER_MOVE_SPEED)
                self.player2.facing = -1
            if arcade.key.RIGHT in self.keys_pressed:
                self.player2.change_x = min(self.player2.change_x + 0.9, PLAYER_MOVE_SPEED)
                self.player2.facing = 1
            if arcade.key.UP in self.keys_pressed and self.player2.on_ground:
                self.player2.change_y = PLAYER_JUMP_SPEED
                self.player2.on_ground = False

            self.player1.update_physics()
            self.player2.update_physics()

            self.ball.change_y -= GRAVITY
            self.ball.center_x += self.ball.change_x
            self.ball.center_y += self.ball.change_y

            if self.ball.left < 0:
                self.ball.left = 0
                self.ball.change_x = -self.ball.change_x * BALL_BOUNCE_DAMPING
            if self.ball.right > SCREEN_WIDTH:
                self.ball.right = SCREEN_WIDTH
                self.ball.change_x = -self.ball.change_x * BALL_BOUNCE_DAMPING


            if self.ball.center_y <= GROUND_Y + 6:
                self.ball.center_y = GROUND_Y + 6
                if abs(self.ball.change_y) > 1:
                    self.ball.change_y = -self.ball.change_y * BALL_BOUNCE_DAMPING
                else:
                    self.ball.change_y = 0
                self.ball.change_x *= 0.98

            self.ball.change_x *= BALL_FRICTION
            self.ball.change_y *= 0.999
            speed = math.hypot(self.ball.change_x, self.ball.change_y)
            if speed > BALL_MAX_SPEED:
                scale = BALL_MAX_SPEED / speed
                self.ball.change_x *= scale
                self.ball.change_y *= scale

            for player in (self.player1, self.player2):
                if arcade.check_for_collision(self.ball, player):
                    dx = self.ball.center_x - player.center_x
                    dy = self.ball.center_y - player.center_y
                    dist = math.hypot(dx, dy)
                    nx = dx / dist if dist != 0 else (1.0 if player.facing > 0 else -1.0)

                    base_speed = 6.0
                    impulse_x = nx * base_speed + player.change_x * 0.6
                    impulse_y = 2.0 + max(0, player.change_y * 0.3)

                    if player.kick_pressed and player.kick_cooldown <= 0:
                        impulse_x += player.facing * 12.0
                        impulse_y += 6.0 if not player.on_ground else 2.0
                        player.kick_cooldown = 0.35
                        player.kick_pressed = False

                    if not player.on_ground:
                        impulse_y += 3.0

                    self.ball.change_x += impulse_x
                    self.ball.change_y += impulse_y

                    push_back = 6
                    self.ball.center_x += nx * push_back

            if self.ball.center_x < GOAL_LEFT_X + 30 and GOAL_BOTTOM < self.ball.center_y < GOAL_TOP:
                self.score_right += 1
                self.goal_text = "¡SIIIIIIIIUUUUUU!"
                self.goal_timer = 2.0
                self.reset_positions_after_goal(scoring_side="right")
                return

            if self.ball.center_x > GOAL_RIGHT_X - 30 and GOAL_BOTTOM < self.ball.center_y < GOAL_TOP:
                self.score_left += 1
                self.goal_text = "¡ENCARA MESSI GOOOOOOOL"
                self.goal_timer = 2.0
                self.reset_positions_after_goal(scoring_side="left")
                return

            if self.goal_timer > 0:
                self.goal_timer -= delta_time
                if self.goal_timer <= 0:
                    self.goal_text = ""
                    self.goal_timer = 0

        except Exception as e:
            err = str(e)
            print("Exception en on_update:", err)
            self._last_exception_text = err

    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)
        if key == arcade.key.S:
            self.player1.kick_pressed = True
        if key == arcade.key.DOWN:
            self.player2.kick_pressed = True

    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)


def main():
    window = FootballHeads()
    arcade.run()


if __name__ == "__main__":
    main()
