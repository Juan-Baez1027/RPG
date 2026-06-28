import random

from player import Player, make_enemy
from dungeon import gen_dungeon, print_map, save_game, load_game


def combat(player, enemy):
    print(f"\na wild {enemy['name']} jumps out! (hp {enemy['hp']})")

    while player.hp > 0 and enemy["hp"] > 0:
        print(f"\n{player.name}: {player.hp}/{player.maxhp} hp, {player.mp}/{player.maxmp} mp   "
              f"{enemy['name']}: {enemy['hp']}/{enemy['maxhp']} hp")
        cmd = input("attack / skill / item / flee > ").strip().lower()

        if cmd in ("attack", "a"):
            dmg = max(1, player.get_atk() - enemy["df"])
            enemy["hp"] -= dmg
            print(f"you hit the {enemy['name']} for {dmg}")

        elif cmd in ("skill", "s"):
            if not player.skills:
                print("you don't know any skills yet")
                continue
            for i, sk in enumerate(player.skills):
                print(f"  {i+1}. {sk[0]} (mp {sk[1]})")
            pick = input("which one? > ").strip()
            if not pick.isdigit() or not (1 <= int(pick) <= len(player.skills)):
                print("uh, that's not a valid skill")
                continue
            sk = player.skills[int(pick) - 1]
            if sk[1] > player.mp:
                print("not enough mp")
                continue
            player.mp -= sk[1]
            dmg = max(1, (player.get_atk() * sk[2]) // 2 - enemy["df"])
            enemy["hp"] -= dmg
            print(f"you cast {sk[0]} for {dmg} damage!")

        elif cmd in ("item", "i"):
            if player.inv.get("Health Potion", 0) <= 0:
                print("you don't have any potions")
                continue
            player.inv["Health Potion"] -= 1
            heal = min(25, player.maxhp - player.hp)
            player.hp += heal
            print(f"drank a potion, healed {heal} hp")
            continue  # using an item doesn't let the enemy double up apparently... actually let it go below

        elif cmd in ("flee", "f", "run"):
            if random.random() < 0.5:
                print("you got away")
                return "fled"
            print("couldn't escape!")

        else:
            print("not sure what that means, try attack/skill/item/flee")
            continue

        if enemy["hp"] <= 0:
            break

        # enemy turn
        edmg = max(1, enemy["atk"] - player.get_df())
        player.hp -= edmg
        print(f"the {enemy['name']} hits you for {edmg}")

    if player.hp <= 0:
        print("\nyou died...")
        return "dead"

    print(f"\nkilled the {enemy['name']}!")
    player.gain_xp(enemy["xp"])
    return "win"


def move_player(player, dungeon, dx, dy):
    nx, ny = player.x + dx, player.y + dy
    if not (0 <= nx < dungeon["w"] and 0 <= ny < dungeon["h"]):
        print("can't go that way")
        return
    if dungeon["grid"][ny][nx] == 1:
        print("there's a wall there")
        return

    player.x, player.y = nx, ny
    pos = (nx, ny)
    dungeon["seen"].add(pos)

    if pos in dungeon["enemies"]:
        e = make_enemy(dungeon["level"])
        result = combat(player, e)
        if result == "dead":
            print("game over!")
            raise SystemExit
        if result == "win":
            del dungeon["enemies"][pos]
    elif pos in dungeon["treasure"]:
        player.add_item("Health Potion", 1)
        del dungeon["treasure"][pos]
        print("found a health potion lying around")
    elif pos == dungeon["exit"]:
        print("found the stairs down")
        go = input("head down to the next level? (y/n) > ").strip().lower()
        if go == "y":
            return "descend"


def help_text():
    print("""
commands:
  n s e w   - move around
  map       - print the map again
  stats     - show your character info
  inv       - check inventory / equipment
  rest      - heal up fully (no cooldown lol, use however much you want)
  save      - save game
  load      - load game
  help      - this
  quit      - leave
""")


def show_stats(p):
    print(f"\n{p.name} - level {p.lvl}")
    print(f"hp {p.hp}/{p.maxhp}   mp {p.mp}/{p.maxmp}")
    print(f"xp {p.xp}/{p.next_xp}")
    print(f"atk {p.get_atk()}  df {p.get_df()}")
    if p.skills:
        print("skills: " + ", ".join(s[0] for s in p.skills))


def main():
    print("=========================")
    print("   TEXT RPG (kind of)")
    print("=========================")
    choice = input("1) new game  2) load game\n> ").strip()

    if choice == "2":
        loaded = load_game()
        if loaded is None:
            name = input("name your hero: ").strip() or "Hero"
            player = Player(name)
            dungeon = gen_dungeon(15, 11, 1)
            player.x, player.y = dungeon["start"]
        else:
            player, dungeon = loaded
    else:
        name = input("name your hero: ").strip() or "Hero"
        player = Player(name)
        dungeon = gen_dungeon(15, 11, 1)
        player.x, player.y = dungeon["start"]

    help_text()
    print_map(dungeon, player.x, player.y)

    moves = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}

    while True:
        cmd = input("\n> ").strip().lower()

        if cmd in moves:
            dx, dy = moves[cmd]
            res = move_player(player, dungeon, dx, dy)
            if res == "descend":
                dungeon = gen_dungeon(15, 11, dungeon["level"] + 1)
                player.x, player.y = dungeon["start"]
                dungeon["seen"].add(dungeon["start"])
            print_map(dungeon, player.x, player.y)

        elif cmd == "map":
            print_map(dungeon, player.x, player.y)

        elif cmd == "stats":
            show_stats(player)

        elif cmd == "inv":
            player.show_inventory()
            ans = input("equip something? type item name or skip > ").strip()
            # super basic equip logic, only handles the starting gear names
            if ans == "Rusty Sword":
                player.weapon = ("Rusty Sword", 3)
                print("equipped rusty sword")
            elif ans == "Leather Armor":
                player.armor = ("Leather Armor", 2)
                print("equipped leather armor")
            elif ans:
                print("can't equip that")

        elif cmd == "rest":
            player.hp = player.maxhp
            player.mp = player.maxmp
            print("all healed up")

        elif cmd == "save":
            save_game(player, dungeon)

        elif cmd == "load":
            loaded = load_game()
            if loaded:
                player, dungeon = loaded
                print_map(dungeon, player.x, player.y)

        elif cmd == "help":
            help_text()

        elif cmd in ("quit", "exit"):
            print("bye!")
            break

        else:
            print("idk that command, type help")


if __name__ == "__main__":
    main()
