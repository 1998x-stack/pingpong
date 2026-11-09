# game.py

import pygame  # 导入pygame库，用于游戏开发
from Box2D import b2World, b2PolygonShape, b2Vec2  # 从Box2D导入物理引擎相关类
from player import Player  # 导入Player类
from ball import Ball  # 导入Ball类
from settings import *  # 导入所有设置

class Game:
    """游戏主类，管理游戏逻辑和对象"""

    def __init__(self):
        """
        初始化游戏
        """
        self.world = b2World(gravity=(0, 0), doSleep=True)  # 创建物理世界，无重力
        self.players = [Player(self.world, 1), Player(self.world, 2)]  # 创建两个玩家
        self.ball = Ball(self.world, self)  # 创建球
        self.create_walls()  # 创建墙壁

        self.scores = {1: 0, 2: 0}  # 初始化得分
        self._active_paddles = set()  # Persisting contacts must not repeat sound/force
        self.font = pygame.font.SysFont(None, 36)  # 创建字体对象

    def create_walls(self):
        """创建游戏边界墙"""
        upper_wall = b2PolygonShape()  # 创建上边界形状
        lower_wall = b2PolygonShape()  # 创建下边界形状

        # 使用SetAsBox创建墙体
        upper_wall.SetAsBox(WIDTH / PPM / 2, 0.1, b2Vec2(WIDTH / PPM / 2, 0.1), 0)
        lower_wall.SetAsBox(WIDTH / PPM / 2, 0.1, b2Vec2(WIDTH / PPM / 2, (HEIGHT / PPM) - 0.1), 0)

        # 创建静态的墙体物体
        self.world.CreateStaticBody(shapes=[upper_wall, lower_wall])

    def _paddle_side(self, first, second):
        """Identify a real ball-to-paddle collision, not a wall contact."""
        if first == self.ball.body:
            other = second
        elif second == self.ball.body:
            other = first
        else:
            return None
        for player in self.players:
            if other == player.body:
                return player.player_number
        return None

    def handle_collisions(self, contacts=None):
        """Return number of *new* paddle hits; do not reapply force each frame.

        Box2D exposes persistent contacts throughout an overlap. Only transitions
        from not-touching to touching should apply an impulse or play a sound.
        """
        if contacts is None:
            contacts = self.world.contacts
        active = set()
        new_hits = 0
        for contact in contacts:
            if not contact.touching:
                continue
            side = self._paddle_side(contact.fixtureA.body, contact.fixtureB.body)
            if side is None:
                continue
            active.add(side)
            if side not in self._active_paddles:
                self.ball.apply_hit_force((1.0 if side == 1 else -1.0, 0.0))
                new_hits += 1
        self._active_paddles = active
        return new_hits

    def update(self, dt):
        """
        更新游戏状态
        :param dt: 时间步长
        """
        keys = pygame.key.get_pressed()  # 获取按键状态
        for player in self.players:
            player.update(keys)  # 更新玩家状态

        self.world.Step(TIME_STEP, 10, 10)  # 更新物理世界
        for player in self.players:
            player.clamp_to_field()
        self.ball.update()  # 更新球的状态

    def draw(self, screen):
        """在 main.py 已绘制的背景上叠加球拍、球和得分。"""
        for player in self.players:
            player.draw(screen)  # 绘制玩家
        self.ball.draw(screen)  # 绘制球
        # 显示得分
        score_text = self.font.render(f"{self.scores[1]} : {self.scores[2]}", True, (255, 255, 255))
        screen.blit(score_text, (WIDTH / 2 - score_text.get_width() / 2, 20))