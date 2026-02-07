"""Main game loop - Sneaky Sasquatch Adventure Game."""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.engine import GameEngine


TITLE_ART = r"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           SNEAKY SASQUATCH ADVENTURE                         ║
║           ~~~~~~~~~~~~~~~~~~~~~~~~~~                         ║
║                                                              ║
║                    __------__                                 ║
║                   /  o    o  \                                ║
║                  |    ____    |                               ║
║                  |   /    \   |                               ║
║                   \  \__/   /                                 ║
║               /\   \______/   /\                              ║
║              /  \  |      |  /  \                             ║
║             / /\ \ |  ()  | / /\ \                            ║
║            / /  \ \|      |/ /  \ \                           ║
║           /_/    \_\      /_/    \_\                          ║
║                  | |      | |                                ║
║                  |_|      |_|                                ║
║                  / \      / \                                ║
║                 /   \    /   \                                ║
║                                                              ║
║     You are a Sasquatch living in the mountains near         ║
║     Pine Valley National Park. Your mission: sneak around,   ║
║     steal food, wear disguises, complete quests, and         ║
║     prepare the ULTIMATE FEAST!                              ║
║                                                              ║
║     Type 'help' for commands.                                ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
  === COMMANDS ===

  MOVEMENT:
    north/south/east/west (or n/s/e/w)  - Move in a direction
    look                                 - Look around
    map                                  - View the world map

  ITEMS:
    take <item>     - Pick up an item
    drop <item>     - Drop an item
    eat <item>      - Eat a food item
    inventory (i)   - View your inventory
    search [spot]   - Search a location (optional: specify spot)

  DISGUISE:
    equip <item>    - Put on a disguise
    unequip         - Remove disguise (go full sasquatch)

  SOCIAL:
    talk [npc]      - Talk to an NPC
    buy <item>      - Buy from a shop/trader
    sell <item>     - Sell an item to a trader
    scare           - ROAR! Scare everyone nearby!

  ACTIVITIES:
    fish            - Go fishing (need rod + water)
    cook            - Cook raw fish (need fire/camp)
    golf            - Play golf (need club + course)
    arcade          - Play arcade (gas station)
    race            - Sprint race on paths/roads

  INFO:
    status          - View your stats
    quests (q)      - View quest log
    skills          - View skill levels
    stats           - View detailed statistics

  SYSTEM:
    save            - Save game
    load            - Load game
    help (h)        - Show this help
    quit            - Exit game
"""


def main():
    print(TITLE_ART)
    engine = GameEngine()

    # Check for save file
    save_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "savegame.json")
    if os.path.exists(save_path):
        answer = input("  Save file found! Load game? (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            engine.load_game()
        else:
            print("  Starting new game!")
            engine.look()
    else:
        engine.look()

    # Print initial messages
    for msg in engine.get_messages():
        print(msg)
    print(engine.get_status())

    # Main game loop
    while engine.running:
        try:
            raw_input = input("\n  > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Thanks for playing Sneaky Sasquatch Adventure!")
            break

        if not raw_input:
            continue

        parts = raw_input.lower().split(maxsplit=1)
        command = parts[0]
        args = parts[1] if len(parts) > 1 else ""

        # Command aliases
        aliases = {
            "n": "north", "s": "south", "e": "east", "w": "west",
            "i": "inventory", "h": "help", "q": "quests",
            "l": "look", "inv": "inventory",
        }
        command = aliases.get(command, command)

        # Process commands
        if command in ("north", "south", "east", "west", "up", "down"):
            engine.move(command)
        elif command == "look":
            engine.look()
        elif command == "map":
            engine.map_view()
        elif command == "take":
            if not args:
                print("  Take what? Usage: take <item name>")
            else:
                engine.take(args)
        elif command == "drop":
            if not args:
                print("  Drop what? Usage: drop <item name>")
            else:
                engine.drop(args)
        elif command == "eat":
            if not args:
                print("  Eat what? Usage: eat <item name>")
            else:
                engine.eat(args)
        elif command == "inventory":
            engine.inventory()
        elif command == "search":
            engine.search(args if args else None)
        elif command == "equip":
            if not args:
                print("  Equip what? Usage: equip <disguise name>")
            else:
                engine.equip(args)
        elif command == "unequip":
            engine.unequip()
        elif command == "talk":
            engine.talk(args if args else None)
        elif command == "buy":
            if not args:
                print("  Buy what? Usage: buy <item name>")
            else:
                engine.buy(args)
        elif command == "sell":
            if not args:
                print("  Sell what? Usage: sell <item name>")
            else:
                engine.sell(args)
        elif command == "scare":
            engine.scare()
        elif command == "fish":
            engine.fish()
        elif command == "cook":
            engine.cook()
        elif command == "golf":
            engine.play_golf()
        elif command == "arcade":
            engine.play_arcade()
        elif command == "race":
            engine.race()
        elif command == "sleep":
            engine.sleep()
        elif command == "status":
            pass  # Status shown every turn
        elif command == "quests":
            engine.quests_status()
        elif command == "skills":
            engine.skills_status()
        elif command == "stats":
            engine.stats()
        elif command == "save":
            engine.save_game()
        elif command == "load":
            engine.load_game()
        elif command == "help":
            print(HELP_TEXT)
            continue  # Skip status print
        elif command == "quit":
            save = input("  Save before quitting? (y/n): ").strip().lower()
            if save in ("y", "yes"):
                engine.save_game()
                for msg in engine.get_messages():
                    print(msg)
            print("\n  Thanks for playing Sneaky Sasquatch Adventure!")
            print("  See you next time, you sneaky creature!\n")
            break
        else:
            print(f"  Unknown command: '{command}'. Type 'help' for commands.")
            continue

        # Check quest completions
        engine.check_quest_completion()

        # Print messages from engine
        for msg in engine.get_messages():
            print(msg)

        # Print status bar
        print(engine.get_status())

    return 0


if __name__ == "__main__":
    sys.exit(main())
