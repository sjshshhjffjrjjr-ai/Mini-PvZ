import random
import sys
import pygame

pygame.init()

# Cấu hình màn hình và lưới
WIDTH, HEIGHT = 900, 540
ROWS, COLS = 5, 9
GRID_X, GRID_Y = 160, 100
CELL_W, CELL_H = 74, 72
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mini PvZ - GitHub Starter")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22, bold=True)

# Màu sắc
GREEN_LIGHT = (126, 200, 80)
GREEN_DARK = (106, 180, 64)
SKY_COLOR = (135, 206, 235)
SUN_COLOR = (255, 215, 0)
PLANT_COLOR = (34, 139, 34)
PEA_COLOR = (50, 205, 50)
ZOMBIE_COLOR = (120, 130, 145)
RED = (220, 50, 50)
WHITE = (255, 255, 255)


class Plant:

  def __init__(self, row, col):
    self.row = row
    self.col = col
    self.x = GRID_X + col * CELL_W + CELL_W // 2
    self.y = GRID_Y + row * CELL_H + CELL_H // 2
    self.hp = 100
    self.cooldown = 0

  def update(self, peas, zombies):
    self.cooldown += 1
    # Chỉ bắn khi có zombie cùng hàng ở phía trước
    has_zombie_ahead = any(
        z.row == self.row and z.x > self.x for z in zombies
    )
    if has_zombie_ahead and self.cooldown >= 75:
      peas.append(Pea(self.row, self.x + 18, self.y))
      self.cooldown = 0

  def draw(self, surface):
    pygame.draw.circle(surface, PLANT_COLOR, (self.x, self.y), 22)
    # Thanh máu nhỏ
    pygame.draw.rect(surface, RED, (self.x - 18, self.y - 30, 36, 5))
    pygame.draw.rect(
        surface,
        PEA_COLOR,
        (self.x - 18, self.y - 30, max(0, int(36 * self.hp / 100)), 5),
    )


class Pea:

  def __init__(self, row, x, y):
    self.row = row
    self.x = x
    self.y = y
    self.speed = 6
    self.damage = 25

  def update(self):
    self.x += self.speed

  def draw(self, surface):
    pygame.draw.circle(surface, PEA_COLOR, (int(self.x), int(self.y)), 7)


class Zombie:

  def __init__(self, row):
    self.row = row
    self.x = WIDTH - 30
    self.y = GRID_Y + row * CELL_H + CELL_H // 2
    self.speed = 0.65
    self.hp = 125
    self.damage_per_frame = 0.4

  def update(self, plants):
    eating = False
    for plant in plants:
      if plant.row == self.row and abs(plant.x - self.x) < 28:
        plant.hp -= self.damage_per_frame
        eating = True
        break
    if not eating:
      self.x -= self.speed

  def draw(self, surface):
    pygame.draw.rect(
        surface, ZOMBIE_COLOR, (int(self.x - 16), int(self.y - 24), 32, 48)
    )


class Sun:

  def __init__(self, x, y, target_y=None):
    self.x = x
    self.y = y
    self.target_y = target_y if target_y is not None else y
    self.radius = 16

  def update(self):
    if self.y < self.target_y:
      self.y += 1.5

  def draw(self, surface):
    pygame.draw.circle(surface, SUN_COLOR, (int(self.x), int(self.y)), self.radius)

  def is_clicked(self, pos):
    mx, my = pos
    return (mx - self.x) ** 2 + (my - self.y) ** 2 <= (self.radius + 8) ** 2


def main():
  sun_points = 100
  selected_plant = False
  plants = []
  peas = []
  zombies = []
  suns = []
  sun_timer = 0
  zombie_timer = 0
  game_over = False

  while True:
    clock.tick(FPS)
    screen.fill(SKY_COLOR)

    for event in pygame.event.get():
      if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()

      if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
        pos = event.pos

        # 1. Nhặt mặt trời
        collected = False
        for sun in suns[:]:
          if sun.is_clicked(pos):
            suns.remove(sun)
            sun_points += 25
            collected = True
            break
        if collected:
          continue

        # 2. Chọn thẻ cây ở góc trên trái
        card_rect = pygame.Rect(20, 15, 130, 55)
        if card_rect.collidepoint(pos):
          if sun_points >= 50:
            selected_plant = not selected_plant
          continue

        # 3. Trồng cây vào ô lưới
        if selected_plant:
          mx, my = pos
          col = (mx - GRID_X) // CELL_W
          row = (my - GRID_Y) // CELL_H
          if 0 <= row < ROWS and 0 <= col < COLS:
            occupied = any(p.row == row and p.col == col for p in plants)
            if not occupied and sun_points >= 50:
              plants.append(Plant(row, col))
              sun_points -= 50
              selected_plant = False

    if not game_over:
      # Sinh mặt trời định kỳ
      sun_timer += 1
      if sun_timer >= 300:
        sx = random.randint(GRID_X, GRID_X + COLS * CELL_W - 20)
        sy_target = random.randint(GRID_Y + 30, GRID_Y + ROWS * CELL_H - 20)
        suns.append(Sun(sx, 20, sy_target))
        sun_timer = 0

      # Sinh zombie định kỳ
      zombie_timer += 1
      if zombie_timer >= 240:
        zombies.append(Zombie(random.randint(0, ROWS - 1)))
        zombie_timer = 0

      # Cập nhật thực thể
      for sun in suns:
        sun.update()

      for plant in plants[:]:
        plant.update(peas, zombies)
        if plant.hp <= 0:
          plants.remove(plant)

      for pea in peas[:]:
        pea.update()
        if pea.x > WIDTH:
          peas.remove(pea)
          continue
        for zombie in zombies[:]:
          if zombie.row == pea.row and abs(zombie.x - pea.x) < 18:
            zombie.hp -= pea.damage
            if pea in peas:
              peas.remove(pea)
            if zombie.hp <= 0:
              zombies.remove(zombie)
            break

      for zombie in zombies:
        zombie.update(plants)
        if zombie.x < GRID_X - 30:
          game_over = True

    # Vẽ lưới sân cỏ
    for r in range(ROWS):
      for c in range(COLS):
        rect = pygame.Rect(
            GRID_X + c * CELL_W, GRID_Y + r * CELL_H, CELL_W, CELL_H
        )
        color = GREEN_LIGHT if (r + c) % 2 == 0 else GREEN_DARK
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, WHITE, rect, 1)

    # Vẽ UI thẻ cây & điểm Sun
    card_color = (255, 255, 150) if selected_plant else WHITE
    pygame.draw.rect(screen, card_color, (20, 15, 130, 55), border_radius=8)
    pygame.draw.rect(screen, (0, 0, 0), (20, 15, 130, 55), 2, border_radius=8)
    screen.blit(font.render("Pea (50)", True, (0, 0, 0)), (35, 30))
    screen.blit(
        font.render(f"SUN: {sun_points}", True, (180, 110, 0)), (175, 30)
    )

    # Vẽ các đối tượng
    for plant in plants:
      plant.draw(screen)
    for pea in peas:
      pea.draw(screen)
    for zombie in zombies:
      zombie.draw(screen)
    for sun in suns:
      sun.draw(screen)

    if game_over:
      over_text = font.render(
          "ZOMBIES ATE YOUR BRAINS! GAME OVER", True, RED
      )
      screen.blit(over_text, (WIDTH // 2 - 190, HEIGHT // 2 - 15))

    pygame.display.flip()


if __name__ == "__main__":
  main()
