import pygame
import random
import math
import sys
import time

# 初始化pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
BACKGROUND_COLOR = (0, 100, 150)  # 深蓝色海洋背景

# 游戏状态
MENU = 0
PLAYING = 1
GAME_OVER = 2
VICTORY = 3  # 新增胜利状态

# 难度设置
DIFFICULTY_EASY = 0
DIFFICULTY_NORMAL = 1
DIFFICULTY_HARD = 2

# 游戏平衡常量
MAX_FISH_SIZE = 500  # 最大鱼类大小
VICTORY_SIZE = 500   # 胜利所需大小
MAX_SHARKS = 3       # 最大鲨鱼数量

# 颜色定义
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
GOLD = (255, 215, 0)

class Bubble:
    def __init__(self):
        self.x = random.randint(20, SCREEN_WIDTH - 20)
        self.y = SCREEN_HEIGHT + 20
        self.size = random.randint(3, 12)
        self.speed = random.uniform(0.5, 2)
        self.wobble = random.uniform(0, math.pi * 2)
        self.wobble_speed = random.uniform(0.02, 0.05)
        self.opacity = random.randint(30, 80)
    
    def update(self):
        self.y -= self.speed
        self.wobble += self.wobble_speed
        self.x += math.sin(self.wobble) * 0.5
        
        # 如果气泡到达顶部，重新生成在底部
        if self.y < -20:
            self.x = random.randint(20, SCREEN_WIDTH - 20)
            self.y = SCREEN_HEIGHT + 20
            self.size = random.randint(3, 12)
    
    def draw(self, screen):
        try:
            # 创建透明的气泡表面
            bubble_surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            # 绘制半透明的气泡
            color = (*WHITE, self.opacity)
            pygame.draw.circle(bubble_surf, color, (self.size, self.size), self.size)
            # 绘制高光
            highlight_pos = (int(self.size * 0.7), int(self.size * 0.7))
            highlight_size = max(2, self.size // 3)
            pygame.draw.circle(bubble_surf, (*WHITE, self.opacity + 30), highlight_pos, highlight_size)
            screen.blit(bubble_surf, (int(self.x - self.size), int(self.y - self.size)))
        except:
            pass  # 防止绘制错误导致游戏崩溃

class Seaweed:
    def __init__(self, x):
        self.x = x
        self.height = random.randint(50, 150)
        self.width = random.randint(15, 30)
        self.color = random.choice([(34, 139, 34), (46, 125, 50), (60, 179, 113)])
        self.sway = 0
        self.sway_speed = random.uniform(0.01, 0.03)
        self.segments = random.randint(3, 5)
    
    def update(self):
        self.sway += self.sway_speed
    
    def draw(self, screen):
        try:
            # 绘制多段海草，每段都有轻微摆动
            segment_height = self.height // self.segments
            for i in range(self.segments):
                y_start = SCREEN_HEIGHT - i * segment_height
                y_end = SCREEN_HEIGHT - (i + 1) * segment_height
                
                # 计算摆动偏移
                sway_offset = math.sin(self.sway + i * 0.5) * (5 + i * 2)
                
                # 绘制海草段
                points = [
                    (self.x - self.width//2, y_start),
                    (self.x + self.width//2, y_start),
                    (self.x + self.width//3 + sway_offset, y_end),
                    (self.x - self.width//3 + sway_offset, y_end)
                ]
                
                # 使用渐变色
                color = tuple(max(0, c - i * 10) for c in self.color)
                pygame.draw.polygon(screen, color, points)
        except:
            pass

class Fish:
    def __init__(self, x, y, size, color, speed):
        self.x = x
        self.y = y
        self.size = min(size, MAX_FISH_SIZE)  # 限制最大大小
        self.color = color
        self.speed = max(0.5, speed)  # 确保最小速度
        self.direction_x = random.choice([-1, 1])
        self.direction_y = random.uniform(-0.5, 0.5)
        self.tail_animation = 0
        self.tail_speed = random.uniform(0.1, 0.2)
        
    def update(self):
        try:
            # 移动鱼
            self.x += self.direction_x * self.speed
            self.y += self.direction_y * self.speed
            
            # 更新尾巴动画
            self.tail_animation += self.tail_speed
            
            # 让鱼能够穿过边界，从另一边出现
            if self.x < -self.size:
                self.x = SCREEN_WIDTH + self.size
            elif self.x > SCREEN_WIDTH + self.size:
                self.x = -self.size
                
            if self.y < -self.size:
                self.y = SCREEN_HEIGHT + self.size
            elif self.y > SCREEN_HEIGHT + self.size:
                self.y = -self.size
        except:
            pass
    
    def draw(self, screen):
        try:
            # 计算鱼的明暗色调
            darker_color = tuple(max(0, c - 30) for c in self.color)
            lighter_color = tuple(min(255, c + 30) for c in self.color)
            
            # 绘制鱼身（椭圆形，带渐变效果）
            fish_rect = pygame.Rect(int(self.x - self.size), int(self.y - self.size//2), 
                                  int(self.size*2), int(self.size))
            pygame.draw.ellipse(screen, self.color, fish_rect)
            
            # 绘制鱼身上的纹理线条
            for i in range(3):
                line_x = int(self.x - self.size//2 + i * self.size//2)
                pygame.draw.line(screen, darker_color, 
                               (line_x, int(self.y - self.size//3)),
                               (line_x, int(self.y + self.size//3)), 1)
            
            # 绘制动态鱼尾（会摆动）
            tail_wave = math.sin(self.tail_animation) * 5
            tail_points = []
            if self.direction_x > 0:  # 向右游
                tail_points = [
                    (int(self.x - self.size), int(self.y - self.size//3)),
                    (int(self.x - self.size*1.5), int(self.y + tail_wave)),
                    (int(self.x - self.size), int(self.y + self.size//3))
                ]
            else:  # 向左游
                tail_points = [
                    (int(self.x + self.size), int(self.y - self.size//3)),
                    (int(self.x + self.size*1.5), int(self.y + tail_wave)),
                    (int(self.x + self.size), int(self.y + self.size//3))
                ]
            pygame.draw.polygon(screen, darker_color, tail_points)
            
            # 绘制眼睛
            eye_size = max(3, self.size // 8)
            if self.direction_x > 0:
                eye_x = int(self.x + self.size//2)
            else:
                eye_x = int(self.x - self.size//2)
            eye_y = int(self.y - self.size//4)
            
            # 眼白
            pygame.draw.circle(screen, WHITE, (eye_x, eye_y), eye_size)
            # 瞳孔
            pygame.draw.circle(screen, (0, 0, 0), (eye_x, eye_y), eye_size//2)
            # 高光
            pygame.draw.circle(screen, WHITE, (eye_x - eye_size//4, eye_y - eye_size//4), eye_size//4)
        except:
            pass

class Player:
    def __init__(self, x, y, difficulty=DIFFICULTY_NORMAL):
        self.x = x
        self.y = y
        self.size = 20
        self.color = GREEN
        self.speed = 5
        self.difficulty = difficulty
        self.direction = 1  # 1为向右，-1为向左
        self.tail_animation = 0  # 添加尾巴动画
        
        # 根据难度设置生命值
        if difficulty == DIFFICULTY_EASY:
            self.lives = 5
            self.growth_multiplier = 2.0  # 简单模式成长速度翻倍
        elif difficulty == DIFFICULTY_NORMAL:
            self.lives = 4
            self.growth_multiplier = 1.0  # 正常成长速度
        else:  # DIFFICULTY_HARD
            self.lives = 3
            self.growth_multiplier = 0.5  # 困难模式成长速度减半
        
        self.score = 0
        
    def update(self, keys):
        try:
            # 玩家控制
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.x -= self.speed
                self.direction = -1  # 向左
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.x += self.speed
                self.direction = 1   # 向右
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.y -= self.speed
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.y += self.speed
            
            # 更新尾巴动画
            self.tail_animation += 0.15
                
            # 边界检测
            self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
            self.y = max(self.size, min(SCREEN_HEIGHT - self.size, self.y))
        except:
            pass
    
    def grow(self, eaten_size):
        try:
            # 根据吃掉的鱼的大小来增长和加分，考虑难度倍数
            growth_amount = max(1, int((eaten_size // 20) * self.growth_multiplier))
            self.size += growth_amount
            
            # 限制最大大小
            self.size = min(self.size, MAX_FISH_SIZE)
            
            score_bonus = max(10, eaten_size)  # 分数奖励至少10分，大鱼给更多分数
            self.score += score_bonus
            
            # 随着体型增大，速度稍微减慢，但有最小速度限制
            if self.speed > 1:
                self.speed = max(1, self.speed - 0.02)
        except:
            pass
    
    def lose_life(self):
        self.lives -= 1
    
    def draw(self, screen):
        try:
            # 计算颜色变化
            darker_color = tuple(max(0, c - 30) for c in self.color)
            lighter_color = tuple(min(255, c + 50) for c in self.color)
            
            # 如果接近胜利大小，给玩家金色光环
            if self.size >= VICTORY_SIZE * 0.8:
                glow_rect = pygame.Rect(int(self.x - self.size - 5), int(self.y - self.size//2 - 5), 
                                      int(self.size*2 + 10), int(self.size + 10))
                pygame.draw.ellipse(screen, GOLD, glow_rect, 3)
            
            # 绘制玩家鱼身（椭圆形，带渐变）
            fish_rect = pygame.Rect(int(self.x - self.size), int(self.y - self.size//2), 
                                  int(self.size*2), int(self.size))
            pygame.draw.ellipse(screen, self.color, fish_rect)
            
            # 绘制鱼身纹理
            for i in range(3):
                line_x = int(self.x - self.size//2 + i * self.size//2)
                pygame.draw.line(screen, lighter_color, 
                               (line_x, int(self.y - self.size//3)),
                               (line_x, int(self.y + self.size//3)), 2)
            
            # 绘制动态鱼尾
            tail_wave = math.sin(self.tail_animation) * 3
            tail_points = []
            if self.direction > 0:  # 向右游
                tail_points = [
                    (int(self.x - self.size), int(self.y - self.size//3)),
                    (int(self.x - self.size*1.5), int(self.y + tail_wave)),
                    (int(self.x - self.size), int(self.y + self.size//3))
                ]
            else:  # 向左游
                tail_points = [
                    (int(self.x + self.size), int(self.y - self.size//3)),
                    (int(self.x + self.size*1.5), int(self.y + tail_wave)),
                    (int(self.x + self.size), int(self.y + self.size//3))
                ]
            pygame.draw.polygon(screen, darker_color, tail_points)
            
            # 绘制眼睛
            eye_size = max(4, self.size // 6)
            if self.direction > 0:
                eye_x = int(self.x + self.size//2)
            else:
                eye_x = int(self.x - self.size//2)
            eye_y = int(self.y - self.size//4)
            
            # 眼白
            pygame.draw.circle(screen, WHITE, (eye_x, eye_y), eye_size)
            # 瞳孔
            pygame.draw.circle(screen, (0, 0, 0), (eye_x, eye_y), eye_size//2)
            # 高光
            pygame.draw.circle(screen, WHITE, (eye_x - eye_size//4, eye_y - eye_size//4), eye_size//3)
            
            # 绘制生命值指示（发光效果）
            if self.lives > 0:
                # 外层光晕
                glow_rect = pygame.Rect(int(self.x - self.size - 3), int(self.y - self.size//2 - 3), 
                                      int(self.size*2 + 6), int(self.size + 6))
                pygame.draw.ellipse(screen, (255, 255, 100), glow_rect, 2)
                # 内层轮廓
                pygame.draw.ellipse(screen, RED, fish_rect, 2)
        except:
            pass

class Shark:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = min(size, MAX_FISH_SIZE)  # 限制鲨鱼大小
        self.color = (70, 70, 70)  # 深灰色鲨鱼
        self.speed = random.uniform(1.5, 3.5)
        self.direction_x = random.choice([-1, 1])
        self.direction_y = random.uniform(-0.3, 0.3)
        
    def update(self):
        try:
            # 移动鲨鱼
            self.x += self.direction_x * self.speed
            self.y += self.direction_y * self.speed
            
            # 让鲨鱼能够穿过边界，从另一边出现
            if self.x < -self.size:
                self.x = SCREEN_WIDTH + self.size
            elif self.x > SCREEN_WIDTH + self.size:
                self.x = -self.size
                
            if self.y < -self.size:
                self.y = SCREEN_HEIGHT + self.size
            elif self.y > SCREEN_HEIGHT + self.size:
                self.y = -self.size
        except:
            pass
    
    def draw(self, screen):
        # 鲨鱼颜色
        darker_color = tuple(max(0, c - 20) for c in self.color)
        
        # 绘制鲨鱼身体（更长更流线型的椭圆形）
        shark_rect = pygame.Rect(self.x - self.size*1.2, self.y - self.size//2, self.size*2.4, self.size)
        pygame.draw.ellipse(screen, self.color, shark_rect)
        
        # 绘制鲨鱼腹部（浅色）
        belly_rect = pygame.Rect(self.x - self.size, self.y - self.size//4, self.size*2, self.size//2)
        pygame.draw.ellipse(screen, (150, 150, 150), belly_rect)
        
        # 绘制鲨鱼尾鳍（更大更锋利）
        tail_points = []
        if self.direction_x > 0:  # 向右游
            tail_points = [
                (self.x - self.size*1.2, self.y - self.size//2),
                (self.x - self.size*2, self.y - self.size//3),
                (self.x - self.size*1.8, self.y),
                (self.x - self.size*2, self.y + self.size//3),
                (self.x - self.size*1.2, self.y + self.size//2)
            ]
        else:  # 向左游
            tail_points = [
                (self.x + self.size*1.2, self.y - self.size//2),
                (self.x + self.size*2, self.y - self.size//3),
                (self.x + self.size*1.8, self.y),
                (self.x + self.size*2, self.y + self.size//3),
                (self.x + self.size*1.2, self.y + self.size//2)
            ]
        pygame.draw.polygon(screen, darker_color, tail_points)
        
        # 绘制背鳍（三角形，更锋利）
        fin_points = [
            (self.x - self.size//4, self.y - self.size//2),
            (self.x, self.y - self.size*1.2),
            (self.x + self.size//4, self.y - self.size//2)
        ]
        pygame.draw.polygon(screen, darker_color, fin_points)
        
        # 绘制侧鳍
        if self.direction_x > 0:
            side_fin_points = [
                (self.x + self.size//3, self.y),
                (self.x + self.size//2, self.y + self.size//3),
                (self.x, self.y + self.size//4)
            ]
        else:
            side_fin_points = [
                (self.x - self.size//3, self.y),
                (self.x - self.size//2, self.y + self.size//3),
                (self.x, self.y + self.size//4)
            ]
        pygame.draw.polygon(screen, darker_color, side_fin_points)
        
        # 绘制鳃裂
        if self.direction_x > 0:
            for i in range(3):
                gill_x = self.x - self.size//3 - i * self.size//8
                pygame.draw.line(screen, darker_color, 
                            (gill_x, self.y - self.size//4),
                            (gill_x - self.size//8, self.y + self.size//4), 2)
        else:
            for i in range(3):
                gill_x = self.x + self.size//3 + i * self.size//8
                pygame.draw.line(screen, darker_color,
                            (gill_x, self.y - self.size//4),
                            (gill_x + self.size//8, self.y + self.size//4), 2)
        
        # 绘制眼睛（更小更凶恶）
        eye_size = max(3, self.size // 10)
        if self.direction_x > 0:
            eye_x = self.x + self.size//2
        else:
            eye_x = self.x - self.size//2
        eye_y = self.y - self.size//3
        
        # 红色眼眶
        pygame.draw.circle(screen, (100, 0, 0), (int(eye_x), int(eye_y)), eye_size + 2)
        # 黑色瞳孔
        pygame.draw.circle(screen, (0, 0, 0), (int(eye_x), int(eye_y)), eye_size)
        # 红色光点
        pygame.draw.circle(screen, (255, 0, 0), (int(eye_x), int(eye_y)), eye_size//2)
        
        # 绘制嘴巴和牙齿
        if self.direction_x > 0:
            # 嘴巴
            mouth_points = [
                (self.x + self.size//2, self.y),
                (self.x + self.size*0.8, self.y - self.size//6),
                (self.x + self.size*0.8, self.y + self.size//6)
            ]
            pygame.draw.polygon(screen, (50, 50, 50), mouth_points)
            
            # 牙齿
            for i in range(4):
                tooth_x = self.x + self.size//2 + i * self.size//10
                # 上排牙齿
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, self.y - self.size//8),
                    (tooth_x + 3, self.y - self.size//8),
                    (tooth_x + 1, self.y - 2)
                ])
                # 下排牙齿
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, self.y + self.size//8),
                    (tooth_x + 3, self.y + self.size//8),
                    (tooth_x + 1, self.y + 2)
                ])
        else:
            # 嘴巴
            mouth_points = [
                (self.x - self.size//2, self.y),
                (self.x - self.size*0.8, self.y - self.size//6),
                (self.x - self.size*0.8, self.y + self.size//6)
            ]
            pygame.draw.polygon(screen, (50, 50, 50), mouth_points)
            
            # 牙齿
            for i in range(4):
                tooth_x = self.x - self.size//2 - i * self.size//10
                # 上排牙齿
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, self.y - self.size//8),
                    (tooth_x - 3, self.y - self.size//8),
                    (tooth_x - 1, self.y - 2)
                ])
                # 下排牙齿
                pygame.draw.polygon(screen, WHITE, [
                    (tooth_x, self.y + self.size//8),
                    (tooth_x - 3, self.y + self.size//8),
                    (tooth_x - 1, self.y + 2)
                ])

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("大鱼吃小鱼 - 修复版")
        self.clock = pygame.time.Clock()
        
        # 安全加载字体
        try:
            self.font = pygame.font.Font(None, 36)
            self.small_font = pygame.font.Font(None, 24)
            self.big_font = pygame.font.Font(None, 72)
        except:
            self.font = pygame.font.SysFont("arial", 36)
            self.small_font = pygame.font.SysFont("arial", 24)
            self.big_font = pygame.font.SysFont("arial", 72)
        
        self.state = MENU
        self.difficulty = DIFFICULTY_NORMAL
        self.selected_difficulty = DIFFICULTY_NORMAL
        
        self.player = None
        self.fishes = []
        self.sharks = []
        self.spawn_timer = 0
        self.shark_spawn_timer = 0
        self.invincible_timer = 0  # 无敌时间
        
        # 背景元素
        self.bubbles = []
        self.seaweeds = []
        self.init_background_elements()
    
    def init_background_elements(self):
        """初始化背景元素"""
        try:
            # 生成气泡
            self.bubbles = []
            for _ in range(15):
                bubble = Bubble()
                bubble.y = random.randint(0, SCREEN_HEIGHT)  # 随机初始位置
                self.bubbles.append(bubble)
            
            # 生成海草
            self.seaweeds = []
            for i in range(8):
                x = random.randint(i * SCREEN_WIDTH // 8, (i + 1) * SCREEN_WIDTH // 8)
                seaweed = Seaweed(x)
                self.seaweeds.append(seaweed)
        except:
            pass
    
    def draw_background(self, screen):
        """绘制海洋背景"""
        try:
            # 绘制渐变背景（从深蓝到浅蓝）
            for i in range(SCREEN_HEIGHT):
                color_ratio = i / SCREEN_HEIGHT
                r = int(0 + color_ratio * 20)
                g = int(50 + color_ratio * 100)
                b = int(100 + color_ratio * 50)
                pygame.draw.line(screen, (r, g, b), (0, i), (SCREEN_WIDTH, i))
            
            # 绘制海底沙地
            sand_points = []
            for x in range(0, SCREEN_WIDTH + 50, 50):
                y = SCREEN_HEIGHT - 30 + math.sin(x * 0.01) * 10
                sand_points.append((x, y))
            sand_points.append((SCREEN_WIDTH, SCREEN_HEIGHT))
            sand_points.append((0, SCREEN_HEIGHT))
            pygame.draw.polygon(screen, (194, 178, 128), sand_points)
            
            # 绘制海草
            for seaweed in self.seaweeds:
                seaweed.update()
                seaweed.draw(screen)
            
            # 绘制气泡
            for bubble in self.bubbles:
                bubble.update()
                bubble.draw(screen)
        except:
            screen.fill(BACKGROUND_COLOR)  # 备用背景
    
    def spawn_fishes(self, count):
        """生成指定数量的鱼"""
        try:
            colors = [BLUE, YELLOW, ORANGE, PURPLE, PINK, RED]
            for _ in range(count):
                # 随机选择鱼的大小，限制在合理范围内
                size = random.randint(10, min(60, MAX_FISH_SIZE // 3))
                
                # 确保鱼不会在玩家附近生成
                attempts = 0
                while attempts < 50:  # 最大尝试次数
                    x = random.randint(size, SCREEN_WIDTH - size)
                    y = random.randint(size, SCREEN_HEIGHT - size)
                    
                    # 如果玩家存在，检查距离
                    if self.player:
                        distance = math.sqrt((x - self.player.x)**2 + (y - self.player.y)**2)
                        if distance > 100:  # 距离玩家至少100像素
                            break
                    else:
                        break  # 如果玩家不存在，直接生成
                    attempts += 1
                
                color = random.choice(colors)
                speed = random.uniform(1, 3)
                fish = Fish(x, y, size, color, speed)
                self.fishes.append(fish)
        except:
            pass
    
    def start_game(self, difficulty):
        """开始游戏，使用指定难度"""
        try:
            self.difficulty = difficulty
            self.player = Player(SCREEN_WIDTH//2, SCREEN_HEIGHT//2, difficulty)
            self.fishes = []
            self.sharks = []
            self.spawn_timer = 0
            self.shark_spawn_timer = 0
            self.invincible_timer = 0
            self.state = PLAYING
            
            # 生成初始鱼群
            self.spawn_fishes(10)
        except:
            self.state = MENU
    
    def spawn_sharks(self):
        """生成鲨鱼"""
        try:
            # 限制屏幕上最多同时存在的鲨鱼数量
            if len(self.sharks) >= MAX_SHARKS or not self.player:
                return
            
            # 根据玩家大小决定鲨鱼刷新概率和大小
            player_size_factor = max(1, self.player.size / 20)  # 基础大小为20
            
            # 刷新概率随玩家大小增加
            spawn_chance = min(0.15, player_size_factor * 0.01)  # 最大15%概率
            
            if random.random() < spawn_chance:
                # 鲨鱼大小范围随玩家大小变化，但有上限
                min_shark_size = max(40, int(self.player.size * 0.8))
                max_shark_size = min(MAX_FISH_SIZE, max(80, int(self.player.size * 1.5)))
                shark_size = random.randint(min_shark_size, max_shark_size)
                
                # 随机选择从哪个边缘出现
                edge = random.choice(['left', 'right', 'top', 'bottom'])
                if edge == 'left':
                    x, y = -shark_size, random.randint(shark_size, SCREEN_HEIGHT - shark_size)
                elif edge == 'right':
                    x, y = SCREEN_WIDTH + shark_size, random.randint(shark_size, SCREEN_HEIGHT - shark_size)
                elif edge == 'top':
                    x, y = random.randint(shark_size, SCREEN_WIDTH - shark_size), -shark_size
                else:  # bottom
                    x, y = random.randint(shark_size, SCREEN_WIDTH - shark_size), SCREEN_HEIGHT + shark_size
                
                shark = Shark(x, y, shark_size)
                self.sharks.append(shark)
        except:
            pass
    
    def check_collisions(self):
        """检查碰撞"""
        try:
            if self.invincible_timer > 0 or not self.player:
                return
                
            # 检查与普通鱼的碰撞
            for fish in self.fishes[:]:  # 使用切片复制列表，避免修改列表时出错
                distance = math.sqrt((self.player.x - fish.x)**2 + (self.player.y - fish.y)**2)
                collision_distance = (self.player.size + fish.size) * 0.7  # 稍微宽松的碰撞检测
                
                if distance < collision_distance:
                    if self.player.size >= fish.size * 0.8:  # 稍微宽松的吃鱼条件
                        # 玩家吃掉小鱼，根据鱼的大小给分数
                        self.player.grow(fish.size)
                        self.fishes.remove(fish)
                        
                        # 检查胜利条件
                        if self.player.size >= VICTORY_SIZE:
                            self.state = VICTORY
                    else:
                        # 玩家被大鱼吃掉，失去生命
                        self.player.lose_life()
                        self.invincible_timer = 120  # 2秒无敌时间（60FPS）
                        if self.player.lives <= 0:
                            self.state = GAME_OVER
            
            # 检查与鲨鱼的碰撞
            for shark in self.sharks[:]:
                distance = math.sqrt((self.player.x - shark.x)**2 + (self.player.y - shark.y)**2)
                collision_distance = (self.player.size + shark.size) * 0.7
                
                if distance < collision_distance:
                    if self.player.size >= shark.size * 0.9:  # 鲨鱼更难吃
                        # 玩家吃掉鲨鱼，获得大量分数
                        self.player.grow(shark.size)
                        self.player.score += shark.size * 2  # 鲨鱼额外奖励分数
                        self.sharks.remove(shark)
                        
                        # 检查胜利条件
                        if self.player.size >= VICTORY_SIZE:
                            self.state = VICTORY
                    else:
                        # 玩家被鲨鱼吃掉，失去生命
                        self.player.lose_life()
                        self.invincible_timer = 120
                        if self.player.lives <= 0:
                            self.state = GAME_OVER
        except:
            pass

    def update_game(self, keys):
        """更新游戏状态"""
        try:
            if not self.player:
                return
                
            self.player.update(keys)
            
            # 更新所有鱼
            for fish in self.fishes:
                fish.update()
            
            # 更新所有鲨鱼
            for shark in self.sharks:
                shark.update()
            
            # 检测碰撞
            self.check_collisions()
            
            # 减少无敌时间
            if self.invincible_timer > 0:
                self.invincible_timer -= 1
            
            # 定期生成新鱼
            self.spawn_timer += 1
            if self.spawn_timer >= 300:  # 每5秒生成新鱼
                self.spawn_fishes(3)
                self.spawn_timer = 0
            
            # 定期生成鲨鱼
            self.shark_spawn_timer += 1
            if self.shark_spawn_timer >= 180:  # 每3秒检查一次鲨鱼生成
                self.spawn_sharks()
                self.shark_spawn_timer = 0
            
            # 如果鱼太少，补充一些
            if len(self.fishes) < 5:
                self.spawn_fishes(2)
        except:
            pass

    def update(self, keys):
        if self.state == PLAYING:
            self.update_game(keys)
    
    def draw(self):
        try:
            if self.state == MENU:
                self.draw_menu()
            elif self.state == PLAYING:
                self.draw_game()
            elif self.state == GAME_OVER:
                self.draw_game_over()
            elif self.state == VICTORY:
                self.draw_victory()
            
            pygame.display.flip()
        except:
            pygame.display.flip()
    
    def draw_menu(self):
        """绘制主菜单"""
        try:
            # 绘制背景
            self.draw_background(self.screen)
            
            # 半透明黑色覆盖层，让文字更清晰
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(100)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            # 绘制标题
            title_text = self.big_font.render("Big Fish Eat Small Fish", True, WHITE)
            title_rect = title_text.get_rect(center=(SCREEN_WIDTH//2, 150))
            self.screen.blit(title_text, title_rect)
            
            # 绘制副标题
            subtitle_text = self.font.render("Select Difficulty:", True, WHITE)
            subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH//2, 250))
            self.screen.blit(subtitle_text, subtitle_rect)
            
            # 难度选项
            difficulties = [
                ("Easy - 5 Lives, Fast Growth", DIFFICULTY_EASY),
                ("Normal - 4 Lives, Normal Growth", DIFFICULTY_NORMAL),
                ("Hard - 3 Lives, Slow Growth", DIFFICULTY_HARD)
            ]
            
            for i, (text, diff) in enumerate(difficulties):
                y_pos = 320 + i * 60
                color = YELLOW if self.selected_difficulty == diff else WHITE
                
                # 绘制选择指示器
                if self.selected_difficulty == diff:
                    indicator_text = self.font.render(">", True, YELLOW)
                    self.screen.blit(indicator_text, (SCREEN_WIDTH//2 - 200, y_pos))
                
                # 绘制难度文本
                diff_text = self.font.render(text, True, color)
                diff_rect = diff_text.get_rect(center=(SCREEN_WIDTH//2, y_pos))
                self.screen.blit(diff_text, diff_rect)
            
            # 绘制控制说明
            control_text = self.small_font.render("Use UP/DOWN arrows to select, ENTER to start", True, WHITE)
            control_rect = control_text.get_rect(center=(SCREEN_WIDTH//2, 550))
            self.screen.blit(control_text, control_rect)
            
            # 绘制游戏目标
            goal_text = self.small_font.render(f"Goal: Grow to size {VICTORY_SIZE} to win!", True, GOLD)
            goal_rect = goal_text.get_rect(center=(SCREEN_WIDTH//2, 580))
            self.screen.blit(goal_text, goal_rect)
        except:
            self.screen.fill((0, 50, 100))
    
    def draw_game(self):
        """绘制游戏画面"""
        try:
            # 绘制背景
            self.draw_background(self.screen)
            
            # 绘制所有鱼
            for fish in self.fishes:
                fish.draw(self.screen)
            
            # 绘制所有鲨鱼
            for shark in self.sharks:
                shark.draw(self.screen)
            
            # 绘制玩家（如果在无敌状态，会闪烁）
            if self.player and (self.invincible_timer == 0 or self.invincible_timer % 10 < 5):
                self.player.draw(self.screen)
            
            # 绘制UI
            self.draw_ui()
        except:
            self.screen.fill(BACKGROUND_COLOR)
    
    def draw_ui(self):
        """绘制用户界面"""
        try:
            if not self.player:
                return
                
            # 创建半透明的UI背景板
            ui_surface = pygame.Surface((220, 180), pygame.SRCALPHA)
            ui_surface.fill((0, 0, 0, 120))
            self.screen.blit(ui_surface, (5, 5))
            
            # 生命值（用心形图标表示）
            lives_text = self.font.render("Lives:", True, WHITE)
            self.screen.blit(lives_text, (10, 10))
            for i in range(self.player.lives):
                heart_x = 90 + i * 25
                heart_y = 25
                # 绘制简单的心形
                pygame.draw.circle(self.screen, RED, (heart_x - 5, heart_y), 5)
                pygame.draw.circle(self.screen, RED, (heart_x + 5, heart_y), 5)
                pygame.draw.polygon(self.screen, RED, [(heart_x - 10, heart_y), 
                                                       (heart_x + 10, heart_y),
                                                       (heart_x, heart_y + 10)])
            
            # 分数
            score_text = self.font.render(f"Score: {self.player.score}", True, WHITE)
            self.screen.blit(score_text, (10, 50))
            
            # 鱼的大小
            size_text = self.font.render(f"Size: {self.player.size}", True, WHITE)
            self.screen.blit(size_text, (10, 90))
            
            # 显示难度
            difficulty_names = ["Easy", "Normal", "Hard"]
            difficulty_colors = [GREEN, YELLOW, RED]
            difficulty_text = self.small_font.render(f"Difficulty: {difficulty_names[self.player.difficulty]}", 
                                                    True, difficulty_colors[self.player.difficulty])
            self.screen.blit(difficulty_text, (10, 130))
            
            # 显示胜利目标进度
            progress = min(100, int((self.player.size / VICTORY_SIZE) * 100))
            progress_text = self.small_font.render(f"Victory Progress: {progress}%", True, GOLD)
            self.screen.blit(progress_text, (10, 155))
            
            # 进度条
            bar_width = 200
            bar_height = 10
            bar_x = 10
            bar_y = 175
            
            # 进度条背景
            pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
            # 进度条填充
            fill_width = int((progress / 100) * bar_width)
            color = GOLD if progress < 100 else GREEN
            pygame.draw.rect(self.screen, color, (bar_x, bar_y, fill_width, bar_height))
            # 进度条边框
            pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        except:
            pass
    
    def draw_game_over(self):
        """绘制游戏结束画面"""
        try:
            # 先绘制最后的游戏画面
            self.draw_background(self.screen)
            
            # 绘制所有鱼（静止状态）
            for fish in self.fishes:
                fish.draw(self.screen)
            for shark in self.sharks:
                shark.draw(self.screen)
            if self.player:
                self.player.draw(self.screen)
            
            # 半透明覆盖层
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(150)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            # 游戏结束文字
            game_over_text = self.big_font.render("Game Over!", True, RED)
            
            if self.player:
                score_text = self.font.render(f"Final Score: {self.player.score}", True, WHITE)
                size_text = self.font.render(f"Final Size: {self.player.size}", True, WHITE)
            else:
                score_text = self.font.render("Final Score: 0", True, WHITE)
                size_text = self.font.render("Final Size: 0", True, WHITE)
            
            restart_text = self.small_font.render("Press R to restart, M for menu, ESC to quit", True, WHITE)
            
            # 居中显示
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 75))
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 10))
            size_rect = size_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 25))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 75))
            
            self.screen.blit(game_over_text, game_over_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(size_text, size_rect)
            self.screen.blit(restart_text, restart_rect)
        except:
            self.screen.fill((50, 0, 0))
    
    def draw_victory(self):
        """绘制胜利画面"""
        try:
            # 先绘制最后的游戏画面
            self.draw_background(self.screen)
            
            # 绘制所有鱼
            for fish in self.fishes:
                fish.draw(self.screen)
            for shark in self.sharks:
                shark.draw(self.screen)
            if self.player:
                self.player.draw(self.screen)
            
            # 金色半透明覆盖层
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(100)
            overlay.fill((50, 50, 0))  # 金色调
            self.screen.blit(overlay, (0, 0))
            
            # 胜利文字
            victory_text = self.big_font.render("VICTORY!", True, GOLD)
            
            if self.player:
                score_text = self.font.render(f"Final Score: {self.player.score}", True, WHITE)
                size_text = self.font.render(f"Final Size: {self.player.size}", True, WHITE)
            else:
                score_text = self.font.render("Final Score: 0", True, WHITE)
                size_text = self.font.render("Final Size: 0", True, WHITE)
            
            congrats_text = self.font.render("Congratulations! You became the biggest fish!", True, GOLD)
            restart_text = self.small_font.render("Press R to restart, M for menu, ESC to quit", True, WHITE)
            
            # 居中显示
            victory_rect = victory_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
            congrats_rect = congrats_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            size_rect = size_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 35))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 85))
            
            self.screen.blit(victory_text, victory_rect)
            self.screen.blit(congrats_text, congrats_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(size_text, size_rect)
            self.screen.blit(restart_text, restart_rect)
        except:
            self.screen.fill((100, 100, 0))
    
    def restart(self):
        """重新开始游戏，使用当前难度"""
        try:
            self.start_game(self.difficulty)
        except:
            self.state = MENU
    
    def run(self):
        running = True
        
        while running:
            try:
                keys = pygame.key.get_pressed()
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                        
                        # 处理菜单状态的按键事件
                        elif self.state == MENU:
                            if event.key == pygame.K_UP:
                                self.selected_difficulty = max(0, self.selected_difficulty - 1)
                            elif event.key == pygame.K_DOWN:
                                self.selected_difficulty = min(2, self.selected_difficulty + 1)
                            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                                self.start_game(self.selected_difficulty)
                        
                        # 处理游戏结束状态的按键事件
                        elif self.state == GAME_OVER or self.state == VICTORY:
                            if event.key == pygame.K_r:
                                self.restart()
                            elif event.key == pygame.K_m:
                                self.state = MENU
                
                self.update(keys)
                self.draw()
                self.clock.tick(FPS)
            except Exception as e:
                print(f"游戏运行时错误: {e}")
                # 尝试恢复到菜单状态
                self.state = MENU
                continue
        
        pygame.quit()
        sys.exit()

# 运行游戏
if __name__ == "__main__":
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏启动错误: {e}")
        pygame.quit()
        sys.exit()
