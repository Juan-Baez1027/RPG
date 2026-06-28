import random
import pickle
import os

# just keeping the save file next to the script, easier than dealing with paths
SAVE_FILE = "savegame.dat"


def gen_dungeon(w, h, dlevel):
    # 1 = wall, 0 = floor. start with all walls and carve a path out
    grid = [[1 for _ in range(w)] for _ in range(h)]
    cx, cy = w // 2, h // 2
    start = (cx, cy)
    grid[cy][cx] = 0
    floors = [(cx, cy)]

    steps = w * h * 3
    for _ in range(steps):
        d = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        nx, ny = cx + d[0], cy + d[1]
        if 0 <= nx < w and 0 <= ny < h:
            cx, cy = nx, ny
            if grid[cy][cx] == 1:
                grid[cy][cx] = 0
                floors.append((cx, cy))

    enemies = {}
    treasure = {}
    spots = floors[1:]
    random.shuffle(spots)

    n_enemies = max(3, len(spots) // 8)
    n_treasure = max(2, len(spots) // 12)

    for p in spots[:n_enemies]:
        enemies[p] = True
    for p in spots[n_enemies:n_enemies + n_treasure]:
        treasure[p] = True

    # exit goes on whatever carved tile is furthest from the start
    exit_tile = max(floors, key=lambda p: abs(p[0] - start[0]) + abs(p[1] - start[1]))
    enemies.pop(exit_tile, None)
    treasure.pop(exit_tile, None)

    return {
        "grid": grid,
        "w": w,
        "h": h,
        "level": dlevel,
        "start": start,
        "enemies": enemies,
        "treasure": treasure,
        "exit": exit_tile,
        "seen": set([start]),
    }


def print_map(d, px, py):
    print(f"\n-- dungeon level {d['level']} --")
    for y in range(d["h"]):
        row = ""
        for x in range(d["w"]):
            if (x, y) == (px, py):
                row += "@"
            elif d["grid"][y][x] == 1:
                row += "#"
            elif (x, y) not in d["seen"]:
                row += " "
            elif (x, y) == d["exit"]:
                row += ">"
            elif (x, y) in d["enemies"]:
                row += "E"
            elif (x, y) in d["treasure"]:
                row += "$"
            else:
                row += "."
        print(row)
    print("legend: @ you, # wall, . floor, E enemy, $ loot, > stairs down")


def save_game(player, dungeon):
    data = {"player": player, "dungeon": dungeon}
    with open(SAVE_FILE, "wb") as f:
        pickle.dump(data, f)
    print(f"saved to {SAVE_FILE}")


def load_game():
    if not os.path.exists(SAVE_FILE):
        print("no save file found")
        return None
    with open(SAVE_FILE, "rb") as f:
        data = pickle.load(f)
    print("loaded save!")
    return data["player"], data["dungeon"]
