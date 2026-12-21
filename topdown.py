# pyrefly: ignore[missing-import]
import pygame, asyncio
# pyrefly: ignore[missing-import]
from pyscript import when
import random
from typing import Any
import math
import time
# pyrefly: ignore[missing-import]
from js import document, alert, prompt
from urllib.parse import quote
# pyrefly: ignore[missing-import]
from pyscript import fetch
# pyrefly: ignore[missing-import]
from pyodide.ffi import JsException

BASE_URL = "https://keyvalue.immanuel.co/api/KeyVal"
APP_KEY = "vg4cazx0"
HIGH_SCORE_CACHE_SECONDS = 30
highScoreCache: tuple[int, str] | None = None
highScoreLastFetch: float | None = None

async def updateVal(key, value):
    safe_key = quote(str(key)[:64], safe="")
    safe_val = quote(str(value)[:1024], safe="")
    
    url = f"{BASE_URL}/UpdateValue/{APP_KEY}/{safe_key}/{safe_val}"
    try:
        response = await fetch(url, method="POST")
    except JsException as error:
        print(f"POST failed for {key}: {error}")
        return False
    
    if response.ok:
        print(f"Updated {key} -> {value}")
        return True
    else:
        print("POST failed:", response.status)
        return False

async def getVal(key):
    safe_key = quote(str(key)[:64], safe="")
    url = f"{BASE_URL}/GetValue/{APP_KEY}/{safe_key}"
    
    try:
        response = await fetch(url)
    except JsException as error:
        print(f"GET failed for {key}: {error}")
        return None

    if response.ok:
        try:
            raw_text = await response.text()
        except JsException as error:
            print(f"GET failed reading {key}: {error}")
            return None
        clean_value = raw_text.strip('"')
        return clean_value
    print(f"GET failed for {key}: HTTP {response.status}")
    return None

async def getHighScore(forceRefresh: bool = False) -> tuple[int, str] | None:
    global highScoreCache, highScoreLastFetch
    now = time.monotonic()
    if (
        not forceRefresh
        and highScoreLastFetch is not None
        and now - highScoreLastFetch < HIGH_SCORE_CACHE_SECONDS
    ):
        return highScoreCache
    highScoreLastFetch = now

    rawScore = await getVal("highscore")
    if rawScore is None:
        return None

    try:
        highScore = int(rawScore) if rawScore.strip() else 0
    except ValueError:
        print(f"GET failed for highscore: invalid value {rawScore!r}")
        return None

    rawName = await getVal("highscoreName")
    name = (
        rawName.strip()
        if rawName and rawName.strip()
        else highScoreCache[1] if highScoreCache else "Unknown"
    )
    highScoreCache = (highScore, name)
    return highScoreCache

def cacheHighScore(highScore, name):
    global highScoreCache, highScoreLastFetch
    highScoreCache = (highScore, name)
    highScoreLastFetch = time.monotonic()

async def getHighScoreText():
    highScoreRecord = await getHighScore()
    if highScoreRecord is None:
        return "High Score: unavailable"
    highScore, name = highScoreRecord
    return f"High Score: {highScore} by {name}"

pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))


pygame.display.set_caption("topdown shooter")
clock = pygame.time.Clock()
@when('click', '#canvas')
def lock_pointer(event):
  if not event.target.ownerDocument.pointerLockElement:
    event.target.requestPointerLock()

def spawnEnemy(spawn_list: list[pygame.Vector2]) -> dict:
    variants = ["regular", "runner", "tank", "sniper", ]
    variant = random.choice(variants)
    if variant in ("regular", "sniper"):
        speedRange = (60, 100)
        health = 2
    elif variant == "runner":
        speedRange = (150, 300)
        health = 1
    elif variant == "tank":
        speedRange = (30, 50)
        health = 3

    return {
        "position": random.choice(spawn_list).copy(),
        "speed": random.uniform(*speedRange),
        "phase": random.uniform(0, math.tau),
        "lane": random.uniform(-50, 50),
        "variant": variant,
        "health": health,
        "maxHealth": health,
        "flashUntil": 0.0,
        "shootTimer": 2.0,  
    }
def font(size: int) -> pygame.font.Font:
    return pygame.font.Font("JetBrainsMono.ttf", size)

healthFont = font(10)
scoreFont = font(24)
ammoFont = font(16)
MARGIN = 20

y_positions = [SCREEN_HEIGHT * 0.17, SCREEN_HEIGHT * 0.5, SCREEN_HEIGHT * 0.83]
x_positions = [SCREEN_WIDTH * 0.19, SCREEN_WIDTH * 0.5, SCREEN_WIDTH * 0.81]

spawnCoords: list[pygame.Vector2] = [
    # Left & Right edges
    *[pygame.Vector2(-MARGIN, y) for y in y_positions],
    *[pygame.Vector2(SCREEN_WIDTH + MARGIN, y) for y in y_positions],
    
    # Top & Bottom edges
    *[pygame.Vector2(x, -MARGIN) for x in x_positions],
    *[pygame.Vector2(x, SCREEN_HEIGHT + MARGIN) for x in x_positions],
]



playerSpeed = 220

crosshairText = scoreFont.render("+", True, (255, 255, 255))
def wrappedDelta(start: pygame.Vector2, end: pygame.Vector2) -> pygame.Vector2:
    width = SCREEN_WIDTH - 28
    height = SCREEN_HEIGHT - 28
    dx = (end.x - start.x + width / 2) % width - width / 2
    dy = (end.y - start.y + height / 2) % height - height / 2
    return pygame.Vector2(dx, dy)

def getAutoaimTarget(player, enemies, autoAim):
    if autoAim and enemies:
        nearest = min(
            enemies,
            key=lambda enemy: player.distance_squared_to(enemy["position"])
        )
        return nearest["position"]
    return pygame.Vector2(pygame.mouse.get_pos())
async def main(): 
    enemyTimer = 1.5
    player = pygame.Vector2(320, 180) 
    bullets = []
    enemyPos = [spawnEnemy(spawnCoords) for _ in range(5)]
    running = True
    gameTime = 0.0
    score = 0
    health = 20
    shield = False
    loot: list[dict[str, str | Any]] = [{'position': pygame.Vector2(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)), 'type': random.choice(['health', 'ammo', 'shield', 'shotgun', 'infAmmo']), 'createdAt': gameTime} for _ in range(5)]
    ammo = 100
    lootTimer = 3
    paused = False
    autoaim = True
    botShootTimer = 0.0
    botShootInterval = 0.1
    botMode = 2
    started = False
    gameOver = False
    highscoreEligible = True
    gameInstructions = [
    "ENTER: Start",
    "WASD: Move",
    "Mouse: Aim",
    "Left-click: Shoot",
    "M: Toggle bot",
    "Green Orb = Health, Yellow Orb = Ammo, Blue Orb = Shield",
    "Purple Orb = Shotgun(10 seconds), Orange Orb = Infinite Ammo(10 seconds)",
    "Shield blocks one hit only",
    "Edges warp sides",
    "TAB: Pause",
    "Blue Enemies = Fast, Grey = Slow, Red = Average, Magenta = Sniper",
    ]
    shotsFired = 0
    shotsHit = 0
    restartBot = False
    shotgunTimer = 0.0
    infAmmoTimer = 0.0
    enemyBullets = []
    def startNewGame():
        nonlocal enemyTimer, player, bullets, enemyPos, gameTime, score
        nonlocal health, loot, ammo, lootTimer, paused, autoaim
        nonlocal botShootTimer, started, gameOver, highscoreEligible, restartBot, shield, shotsFired, shotsHit
        nonlocal shotgunTimer, infAmmoTimer, enemyBullets

        enemyTimer = 1.5
        player = pygame.Vector2(320, 180)
        bullets = []
        enemyPos = [spawnEnemy(spawnCoords) for _ in range(5)]
        gameTime = 0.0
        score = 0
        health = 20
        shield = False
        loot = [
            {
                'position': pygame.Vector2(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)),
                'type': random.choice(['health', 'ammo', 'shield', 'shotgun', 'infAmmo']),
                'createdAt': gameTime
            }
            for _ in range(5)
        ]
        ammo = 100
        lootTimer = 3
        paused = False
        autoaim = False
        botShootTimer = 0.0
        started = True
        gameOver = False
        highscoreEligible = True
        shotsFired = 0
        shotsHit = 0
        shotgunTimer = 0.0
        infAmmoTimer = 0.0
        enemyBullets = []
    while running:
        
        if not paused and not gameOver:
            dt = min(clock.tick(60) / 1000, 0.05)
            botShootTimer = max(0.0, botShootTimer - dt)
            shotgunTimer = max(0.0, shotgunTimer - dt)
            infAmmoTimer = max(0.0, infAmmoTimer - dt)
            gameTime += dt
            if enemyTimer> 0:
                enemyTimer -= dt
            if enemyTimer <= 0:
                enemyPos.append(spawnEnemy(spawnCoords))
                enemyTimer = max(0.8, 1 - score * 0.005)
            if lootTimer > 0:
                lootTimer -= dt
            loot = [
                item for item in loot
                if gameTime - item['createdAt'] < 10
            ]
            if lootTimer <= 0:
                if len(loot) < 20:
                    loot.append({'position': pygame.Vector2(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)), 'type': random.choice(['health', 'ammo', 'shield', 'shotgun', 'infAmmo']), 'createdAt': gameTime})
                lootTimer = 3
            
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif not started and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    startNewGame()
                elif started and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and (ammo > 0 or infAmmoTimer > 0):
                    target = getAutoaimTarget(player, enemyPos, autoaim)
                    direction = target - player
                    if direction.length_squared() > 0:
                        baseVelocity = direction.normalize() * 1200
                        if shotgunTimer > 0:
                            for angle in (-10, 0, 10):
                                shotsFired += 1
                                bullets.append([player.copy(), baseVelocity.rotate(angle), None])
                        else:
                            shotsFired += 1
                            bullets.append([player.copy(), direction.normalize() * 1200, None])
                    if infAmmoTimer <= 0:
                        ammo -= 1
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                    paused = True
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_m and started:
                    autoaim = not autoaim
                    highscoreEligible = False
                
            
            # BOT CODE STARTS HERE
            if botMode in (1,2) and autoaim or not started:
                ammoLoot = min(
                    (item for item in loot if item["type"] == "ammo"),
                    key=lambda item: wrappedDelta(player, item["position"]).length_squared(),
                    default=None,
                )
                healthLoot = min(
                    (item for item in loot if item["type"] == "health"),
                    key=lambda item: wrappedDelta(player, item["position"]).length_squared(),
                    default=None,
                )
                shieldLoot = min(
                    (item for item in loot if item["type"] == "shield"),
                    key=lambda item: wrappedDelta(player, item["position"]).length_squared(),
                    default=None,
                )
                shotgunLoot = min(
                    (item for item in loot if item["type"] == "shotgun"),
                    key=lambda item: wrappedDelta(player, item["position"]).length_squared(),
                    default=None,
                )
                infAmmoLoot = min(
                    (item for item in loot if item["type"] == "infAmmo"),
                    key=lambda item: wrappedDelta(player, item["position"]).length_squared(),
                    default=None,
                )
                if ammo <= 90 and ammoLoot is not None:
                    loots = ammoLoot
                elif infAmmoLoot is not None:
                    loots = infAmmoLoot
                elif shotgunLoot is not None:
                    loots = shotgunLoot
                elif health <= 15 and healthLoot is not None:
                    loots = healthLoot
                elif shieldLoot is not None and not shield:
                    loots = shieldLoot
                else:
                    loots = None
                moveDir = pygame.Vector2()

                if loots is not None:
                    toLoot = wrappedDelta(player, loots["position"])
                    if toLoot.length_squared() > 0:
                        moveDir += toLoot.normalize()

                avoidDist = 110
                nearestEnemy = min(
                    enemyPos,
                    key=lambda enemy: wrappedDelta(enemy["position"], player).length_squared(),
                    default=None,
                )

                if nearestEnemy is not None:
                    away = wrappedDelta(nearestEnemy["position"], player)
                    if 0 < away.length() < avoidDist:
                        moveDir = away.normalize()
                if moveDir.length_squared() > 0:
                    player += moveDir.normalize() * playerSpeed * dt
            if botMode == 2 and autoaim or not started:
                if botShootTimer <= 0 and (ammo > 0 or infAmmoTimer > 0):
                    target = min(
                        (
                            enemy for enemy in enemyPos
                            if screen.get_rect().collidepoint(enemy["position"])
                            and not any(bullet[2] is enemy for bullet in bullets)
                        ),
                        key=lambda enemy: player.distance_squared_to(enemy["position"]),
                        default=None
                    )
                    if target is not None:
                        direction = target["position"] - player
                        if direction.length_squared() > 0:
                            baseVelocity = direction.normalize() * 1200
                            if shotgunTimer > 0:
                                for angle in (-10, 0, 10):
                                    shotsFired += 1
                                    bullets.append([player.copy(), baseVelocity.rotate(angle), target if angle == 0 else None])
                            else:
                                shotsFired += 1
                                bullets.append([player.copy(), baseVelocity, target])
                            if infAmmoTimer <= 0:
                                ammo -= 1
                            botShootTimer = botShootInterval




            keys = pygame.key.get_pressed()
            movement = pygame.Vector2(0,0)
            if started:
                movement = pygame.Vector2(
                    keys[pygame.K_d] - keys[pygame.K_a],
                    keys[pygame.K_s] - keys[pygame.K_w],
                )
            if movement.length_squared() > 0:
                player += movement.normalize() * playerSpeed * dt
            if player.x < 14:
                player.x = SCREEN_WIDTH - 14
            elif player.x > SCREEN_WIDTH - 14:
                player.x = 14

            if player.y < 14:
                player.y = SCREEN_HEIGHT - 14
            elif player.y > SCREEN_HEIGHT - 14:
                player.y = 14
            for bullet in bullets:
                bullet[0] += bullet[1] * dt
            bullets = [
                bullet for bullet in bullets
                if screen.get_rect().collidepoint(bullet[0])
            ]
            screen.fill((30, 30, 40))
            for x in range(0, SCREEN_WIDTH, 80):
                pygame.draw.line(screen, (38, 38, 50), (x, 0), (x, SCREEN_HEIGHT))
            for y in range(0, SCREEN_HEIGHT, 80):
                pygame.draw.line(screen, (38, 38, 50), (0, y), (SCREEN_WIDTH, y))

            # DRAW LOOT ITEMS
            pulseRadius = 10 + int(2 * math.sin(gameTime * 1.5))
            for item in loot:
                if item['type'] == 'shield':
                    pygame.draw.circle(
                        screen,
                        (50, 150, 250),
                        item['position'],
                        pulseRadius,
                    )
                elif item['type'] == 'ammo':
                    pygame.draw.circle(
                        screen,
                        (200, 200, 50),
                        item['position'],
                        pulseRadius,
                    )
                elif item['type'] == 'health':
                    pygame.draw.circle(
                        screen,
                        (100, 200, 100),
                        item['position'],
                        pulseRadius,
                    )
                elif item['type'] == 'shotgun':
                    pygame.draw.circle(
                        screen,
                        (180, 20, 255),
                        item['position'],
                        pulseRadius,
                    )
                elif item['type'] == 'infAmmo':
                    pygame.draw.circle(
                        screen,
                        (255, 140, 0),
                        item['position'],
                        pulseRadius,
                    )
            # DRAW PLAYER AND BULLETS
            pygame.draw.line(screen, (100, 110, 130), player, getAutoaimTarget(player, enemyPos, autoaim), 2)
            pygame.draw.circle(screen, (90, 210, 170), player, 14)
            if shield:
                pygame.draw.circle(screen, (50, 150, 250), player, 18, 2)
            if shotgunTimer > 0:
                pygame.draw.circle(screen, (180, 20, 255), player, 21, 2)
            if infAmmoTimer > 0:
                pygame.draw.circle(screen, (255, 140, 0), player, 24, 2)

            for position, _velocity, _target in bullets:
                pygame.draw.line(screen, (255, 220, 100), position, position - _velocity * 0.015, 4)


            # DRAW ENEMIES
            for enemy in enemyPos:
                position = enemy["position"]
                color = (255, 0, 0)
                radius = 15
                dim = enemy["health"] / enemy["maxHealth"]
                if enemy["variant"] == "runner":
                    color = (56, 189, 248)
                    radius = 13
                elif enemy["variant"] == "tank":
                    color = (130, 140, 158)
                    radius = 20
                elif enemy["variant"] == "sniper":
                    color = (232, 121, 249)
                    radius = 14
                color = tuple(int(c * dim) for c in color)
                if gameTime < enemy["flashUntil"]:
                    color = (235, 245, 255)
                pygame.draw.circle(screen, color, position, radius)
                towardPlayer = player - position
                if towardPlayer.length_squared() > 0:
                    if enemy["variant"] == "sniper":
                        if towardPlayer.length() > 450:
                            position += towardPlayer.normalize() * enemy["speed"] * dt
                        enemy["shootTimer"] -= dt
                        if enemy["shootTimer"] <= 0:
                            enemyBullets.append([position.copy(), towardPlayer.normalize() * 600])
                            enemy["shootTimer"] = 2.0
                    else:
                        forward = towardPlayer.normalize()
                        sideways = pygame.Vector2(-forward.y, forward.x)
                        wiggle = math.sin(gameTime * 2 + enemy["phase"]) * 15
                        offset = enemy["lane"] + wiggle
                        target = player + sideways * offset
                        moveDir = target - position
                        if moveDir.length_squared() > 0:
                            position += moveDir.normalize() * enemy["speed"] * dt
            for bullet in enemyBullets[:]:
                bullet[0] += bullet[1] * dt
                pygame.draw.circle(screen, (255, 80, 120), bullet[0], 5)

                if bullet[0].distance_to(player) < 19:
                    enemyBullets.remove(bullet)
                    if shield:
                        shield = False
                    else:
                        health -= 2
                    break
                elif not screen.get_rect().collidepoint(bullet[0]):
                    enemyBullets.remove(bullet)

            # SCORING
            for enemy in enemyPos[:]:
                enemyHit = False
                for bullet in bullets[:]:
                    if enemy["position"].distance_to(bullet[0]) < 17:
                        bullets.remove(bullet)
                        shotsHit += 1
                        enemy["health"] -= 1
                        enemy["flashUntil"] = gameTime + 0.12
                        knockback = 12 if enemy["variant"] == "tank" else 35
                        enemy["position"] += bullet[1].normalize() * knockback
                        if enemy["health"] <= 0:
                            enemyPos.remove(enemy)
                            if random.randint(1,4) == 1:
                                loot.append({'position': enemy["position"].copy(), 'type': random.choice(['health', 'ammo', 'shield', 'shotgun', 'infAmmo']), 'createdAt': gameTime})
                            
                            if enemy["variant"] in ("runner", "tank", "sniper"):
                                score += 3
                            else:
                                score += 2
                        
                        enemyHit = True
                        break
                if enemyHit:
                    continue
                if enemy["position"].distance_to(player) < 27:
                    enemyPos.remove(enemy)
                    if shield:
                        shield = False
                    elif enemy["variant"] == "runner":
                        health -= 1
                    elif enemy["variant"] == "tank":
                        health -= 3
                    else:
                        health -= 2
            if health <= 0:
                if not started:
                    restartBot = True
                gameOver = True
                document.exitPointerLock()
                if highscoreEligible and started:
                    highScoreRecord = await getHighScore(forceRefresh=True)
                    if highScoreRecord is None:
                        print("High score could not be verified; skipping the save.")
                    elif score > highScoreRecord[0]:
                        scoreSaved = await updateVal("highscore", str(score))
                        highScoreName = (prompt("New high score! Enter your name:") or "").strip() or "Unknown"
                        nameSaved = await updateVal("highscoreName", highScoreName)
                        cacheHighScore(score, highScoreName)
                        if not scoreSaved or not nameSaved:
                            print("High score could not be fully saved; keeping it for this session.")

            if restartBot:
                startNewGame()
                started = False
                autoaim = True
                restartBot = False

            
            if health > 12:
                color = (29, 136, 29)
            elif health > 6:
                color = (196, 150, 23)
            elif health > 3:
                color = (229, 101, 46)
            else:
                color = (200, 30, 30)

            healthBackdrop = healthFont.render(f"{"█" * 20}", True, (166,166,166))
            healthText = healthFont.render(f"{"█" * health}", True, color)
            accuracy = (shotsHit / shotsFired * 100) if shotsFired > 0 else 0
            accuracyText = scoreFont.render(f"Accuracy: {accuracy:.1f}%", True, (255, 255, 255))
            if infAmmoTimer > 0:
                ammoText = ammoFont.render(f"Ammo: INF ({infAmmoTimer:.1f}s)", True, (255, 140, 0))
            else:
                ammoText = ammoFont.render(f"Ammo: {ammo}/100", True, (255, 255, 255) if ammo > 0 else (200, 30, 30))
            shotgunText = ammoFont.render(f"{f'Shotgun: ({shotgunTimer:.1f}s)' if shotgunTimer > 0 else ''}", True, (180, 20, 255) if shotgunTimer > 0 else (255, 255, 255))
            scoreText = scoreFont.render(f"Score: {score}", True, (255, 255, 255))
            screen.blit(scoreText, (10, 10))
            enemyTimerText = scoreFont.render(f"Enemy spawn timer: {max(0.8, 1 - score * 0.005):.2f}s", True, (255, 255, 255))
            screen.blit(enemyTimerText, (10, 50))
            screen.blit(accuracyText, (10, 130))
            
            highScoreRecord = await getHighScore()
            if highScoreRecord is None or not started or not highscoreEligible:
                highscoreLabel = "High Score: unavailable"
            else:
                highScore, highScoreName = highScoreRecord
                highscoreLabel = (
                    f"High Score: {highScoreName if score < highScore else 'You'} - "
                    f"{highScore if score < highScore else score}"
                )
            highscoreText = scoreFont.render(highscoreLabel, True, (255, 255, 255))
           
            screen.blit(highscoreText, (10, 90))

            barWidth = healthBackdrop.get_width()
            barHeight = healthBackdrop.get_height()

            barX = int(player.x - barWidth / 2)
            barY = int(player.y - 14 - barHeight - 4)

            if barY < 0:
                barY = int(player.y + 14 + 4)

            barX = max(0, min(SCREEN_WIDTH - barWidth, barX))

            #

            ammoWidth = ammoText.get_width()
            ammoHeight = ammoText.get_height()

            ammoX = int(player.x - ammoWidth / 2)
            ammoY = int(player.y - 14 - ammoHeight - 16)

            if ammoY < 0:
                ammoY = int(player.y + 14 + 16)

            ammoX = max(0, min(SCREEN_WIDTH - ammoWidth, ammoX))

            shotgunWidth = shotgunText.get_width()
            shotgunHeight = shotgunText.get_height()

            shotgunX = int(player.x - shotgunWidth / 2)
            shotgunY = int(player.y - 14 - shotgunHeight - 16 - ammoHeight - 4)

            if shotgunY < 0:
                shotgunY = int(player.y + 14 + 16 + ammoHeight + 4)

            shotgunX = max(0, min(SCREEN_WIDTH - shotgunWidth, shotgunX))


            screen.blit(healthBackdrop, (barX, barY))
            screen.blit(healthText, (barX, barY))
            screen.blit(ammoText, (ammoX, ammoY))
            screen.blit(shotgunText, (shotgunX, shotgunY))

            for item in loot:
                if player.distance_to(item['position']) < 22:
                    if item['type'] == 'health':
                        health = min(20, health + 5)
                    elif item['type'] == 'ammo':
                        ammo = min(100, ammo + 10)
                    elif item['type'] == 'shield':
                        shield = True
                    elif item['type'] == 'shotgun':
                        shotgunTimer += 10.0
                    elif item['type'] == 'infAmmo':
                        infAmmoTimer += 10.0
                    loot.remove(item)
            if not started:
                message = gameInstructions.copy()
                message += [await getHighScoreText()]
                for i in range(len(message)):
                    menuText = scoreFont.render(message[i], True, (255, 255, 255))
                    screen.blit(
                        menuText,
                        (
                            SCREEN_WIDTH // 2 - menuText.get_width() // 2,
                            SCREEN_HEIGHT // 2 - menuText.get_height() // 2 + i * 30,
                        ),
                    )
            if health <= 5 and int(gameTime * 2) % 2 == 0:
                pygame.draw.rect(screen, (200, 30, 30), screen.get_rect(), 5)
            screen.blit(crosshairText, (getAutoaimTarget(player, enemyPos, autoaim).x - crosshairText.get_width() // 2, getAutoaimTarget(player, enemyPos, autoaim).y - crosshairText.get_height() // 2))
            pygame.display.flip()

        
            # pyrefly: ignore[invalid-syntax]
            await asyncio.sleep(0)
        else:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if gameOver and event.key == pygame.K_q:
                        running = False
                    elif gameOver and event.key == pygame.K_RETURN:
                        startNewGame()
                    elif started and paused and event.key == pygame.K_TAB:
                        paused = False

            screen.fill((30, 30, 40))
            for x in range(0, SCREEN_WIDTH, 80):
                pygame.draw.line(screen, (38, 38, 50), (x, 0), (x, SCREEN_HEIGHT))
            for y in range(0, SCREEN_HEIGHT, 80):
                pygame.draw.line(screen, (38, 38, 50), (0, y), (SCREEN_WIDTH, y))

            if gameOver:
                message = [f"Game over! Score: {score}. Press Q to quit, or ENTER to restart.", f"Accuracy: {(shotsHit / shotsFired * 100) if shotsFired > 0 else 0:.1f}%"]
            elif not started:
                message = gameInstructions.copy()
            elif paused:
                message = ["Paused. Press TAB to resume."]
            else:
                message = []
            message += [await getHighScoreText()]
            for i in range(len(message)):
                menuText = scoreFont.render(message[i], True, (255, 255, 255))
                screen.blit(
                    menuText,
                    (
                        SCREEN_WIDTH // 2 - menuText.get_width() // 2,
                        SCREEN_HEIGHT // 2 - menuText.get_height() // 2 + i * 30,
                    ),
                )
            pygame.display.flip()
            await asyncio.sleep(0)
    pygame.quit()

asyncio.run(main())