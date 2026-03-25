SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60

# 游戏状态
MENU = 0
PLAYING = 1
PAUSED = 2
SETTLEMENT = 3

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
BROWN = (139, 69, 19)
LIGHT_BROWN = (210, 180, 140)
LIGHT_BLUE = (173, 216, 230)

# 主厨属性
CHEF_SPEED = 5
CHEF_SIZE = 40
CHEF_COLOR = BLUE
MAX_STAMINA = 100
STAMINA_REGEN = 0.5
SKILL_DRAIN = 2
SKILL_SPEED_MULTIPLIER = 2

# 资源系统
STARTING_GOLD = 1000
STARTING_STAMINA = 100

# 食材类型
INGREDIENTS = {
    "vegetable": {"name": "蔬菜", "price": 10, "color": GREEN},
    "meat": {"name": "肉类", "price": 20, "color": RED},
    "flour": {"name": "面粉", "price": 5, "color": YELLOW}
}

# 菜谱
RECIPES = {
    "salad": {"name": "沙拉", "ingredients": {"vegetable": 2}, "time": 5, "price": 50},
    "steak": {"name": "牛排", "ingredients": {"meat": 1, "vegetable": 1}, "time": 10, "price": 100},
    "pasta": {"name": "意面", "ingredients": {"flour": 2, "meat": 1}, "time": 8, "price": 80}
}

# 顾客类型
CUSTOMER_TYPES = {
    "normal": {"name": "普通顾客", "wait_time": 60, "tip": 0},
    "critic": {"name": "美食评论家", "wait_time": 30, "tip": 50}
}
