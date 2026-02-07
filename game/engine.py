"""Core game engine - handles player actions, stealth, inventory, and game state."""

import random
import json
import os
from game.models import (
    Player, ItemType, Disguise, TimeOfDay, Weather, Location
)
from game.items import get_all_items
from game.world import build_world
from game.npcs import build_npcs, build_quests


class GameEngine:
    def __init__(self):
        self.player = Player()
        self.locations = build_world()
        self.npcs = build_npcs()
        self.quests = build_quests()
        self.all_items = get_all_items()
        self.weather = Weather.SUNNY
        self.running = True
        self.message_log = []
        self.bear_active = False
        self.bear_chased = False
        self.lure_placed = False
        self.ice_bought = False
        self.treasure_dug = False
        self.feast_items_delivered = []
        self.game_won = False
        self._seed_world()

    def _seed_world(self):
        """Place initial items and set up the world."""
        self.locations["berry_bushes"].items.append("berries")
        self.locations["berry_bushes"].items.append("berries")
        self.locations["campsite_a"].items.append("apple")
        self.locations["campsite_a"].items.append("sandwich")
        self.locations["campsite_b"].items.append("pizza_slice")
        self.locations["snack_bar"].items.append("donut")
        self.locations["ranger_station"].items.append("donut")
        self.locations["deep_forest"].items.append("mushroom")
        self.locations["deep_forest"].items.append("mushroom")
        self.locations["forest_path"].items.append("pinecone")
        self.locations["hidden_grove"].items.append("shiny_rock")
        self.locations["parking_lot"].items.append("lost_wallet")
        self.locations["golf_course"].items.append("golf_club")
        self.locations["fishing_lake"].items.append("pinecone")
        self.locations["sasquatch_cave"].items.append("berries")

    def log(self, message):
        self.message_log.append(message)

    def get_messages(self):
        msgs = list(self.message_log)
        self.message_log.clear()
        return msgs

    def current_location(self) -> Location:
        return self.locations[self.player.current_location]

    def get_status(self):
        """Return player status string."""
        hunger_bar = self._make_bar(self.player.hunger, self.player.max_hunger)
        disguise_name = self.player.current_disguise.value.replace("_", " ").title()
        if self.player.current_disguise == Disguise.NONE:
            disguise_name = "None (Full Sasquatch)"
        time_str = self.player.time_of_day.value.title()
        weather_str = self.weather.value.title()

        return (
            f"\n{'='*50}\n"
            f"  Day {self.player.day} | {time_str} | {weather_str}\n"
            f"  Hunger: {hunger_bar} {self.player.hunger}/{self.player.max_hunger}\n"
            f"  Money: ${self.player.money} | Stealth: {self.player.stealth}\n"
            f"  Disguise: {disguise_name}\n"
            f"  Location: {self.current_location().name}\n"
            f"{'='*50}"
        )

    def _make_bar(self, current, maximum):
        filled = int((current / maximum) * 20)
        empty = 20 - filled
        if current > 60:
            return f"[{'#' * filled}{'.' * empty}]"
        elif current > 30:
            return f"[{'#' * filled}{'.' * empty}]"
        else:
            return f"[{'!' * filled}{'.' * empty}]"

    def look(self):
        """Describe the current location."""
        loc = self.current_location()
        loc.visited = True
        if loc.location_id not in self.player.discovered_locations:
            self.player.discovered_locations.append(loc.location_id)
            self.log(f"  ** New location discovered: {loc.name}! **")

        self.log(f"\n--- {loc.name} ---")
        if loc.ascii_art:
            self.log(loc.ascii_art)
        self.log(f"  {loc.description}")

        if loc.items:
            item_names = []
            for item_id in loc.items:
                if item_id in self.all_items:
                    item_names.append(self.all_items[item_id].name)
            if item_names:
                self.log(f"\n  You can see: {', '.join(item_names)}")

        if loc.connections:
            dirs = []
            for direction, dest_id in loc.connections.items():
                dest = self.locations[dest_id]
                dirs.append(f"    {direction.upper()}: {dest.name}")
            self.log("\n  Exits:")
            for d in dirs:
                self.log(d)

        npcs_here = [n for n in self.npcs.values() if n.location_id == loc.location_id]
        if npcs_here:
            self.log("\n  People here:")
            for npc in npcs_here:
                self.log(f"    - {npc.name}: {npc.description}")

        if loc.searchable_spots:
            self.log(f"\n  Searchable spots: {', '.join(s.replace('_', ' ') for s in loc.searchable_spots)}")

        if loc.danger_level > 0:
            danger_words = ["", "Low", "Moderate", "High", "Very High", "Extreme"]
            d = min(loc.danger_level, 5)
            self.log(f"\n  Danger Level: {danger_words[d]}")

    def move(self, direction):
        """Move in a direction."""
        loc = self.current_location()
        direction = direction.lower()

        aliases = {"n": "north", "s": "south", "e": "east", "w": "west",
                   "u": "up", "d": "down"}
        direction = aliases.get(direction, direction)

        if direction not in loc.connections:
            self.log(f"  You can't go {direction} from here.")
            return False

        dest_id = loc.connections[direction]
        dest = self.locations[dest_id]

        if dest.requires_disguise and dest.requires_disguise != Disguise.NONE:
            if self.player.current_disguise == Disguise.NONE:
                self.log(f"  You can't go there looking like a SASQUATCH!")
                self.log(f"  You need a disguise: {dest.requires_disguise.value.replace('_', ' ').title()}")
                self.log(f"  (Any disguise of equal or higher level will also work.)")
                return False

            disguise_levels = {
                Disguise.NONE: 0, Disguise.HUMAN: 1, Disguise.GOLF: 2,
                Disguise.CHEF: 2, Disguise.RANGER: 3, Disguise.BUSINESS: 4,
            }
            required_level = disguise_levels.get(dest.requires_disguise, 0)
            current_level = disguise_levels.get(self.player.current_disguise, 0)
            if current_level < required_level:
                self.log(f"  Your current disguise isn't good enough for this area.")
                self.log(f"  You need: {dest.requires_disguise.value.replace('_', ' ').title()}")
                return False

        if dest_id == "island" and "boat_key" not in [i if isinstance(i, str) else i.name for i in self.player.inventory]:
            has_boat_key = any(
                (item_id == "boat_key" if isinstance(item_id, str) else False)
                for item_id in self.player.inventory
            )
            if not has_boat_key:
                self.log("  The speedboat is locked! You need the Boat Key to reach the island.")
                return False

        self.player.current_location = dest_id
        self.player.hunger -= 2
        self._check_hunger()
        self._advance_time()
        self._random_events()
        self.log(f"\n  You sneak {direction} to {dest.name}...")
        self.look()
        self._check_stealth(dest)
        return True

    def _check_stealth(self, location):
        """Check if the player gets spotted."""
        if location.danger_level == 0:
            return
        base_chance = location.danger_level * 15
        stealth_mod = self.player.stealth // 5
        disguise_bonus = 0
        if self.player.current_disguise != Disguise.NONE:
            disguise_bonus = 20
            if self.player.equipped_disguise_item:
                disguise_bonus += self.player.equipped_disguise_item.stealth_bonus
        detection_chance = max(5, base_chance - stealth_mod - disguise_bonus)
        roll = random.randint(1, 100)
        if roll <= detection_chance:
            self._get_spotted(location)

    def _get_spotted(self, location):
        """Handle getting spotted."""
        self.player.times_caught += 1
        self.log("\n  !! SPOTTED !!")
        reactions = [
            "  'HEY! Is that a... SASQUATCH?!'",
            "  'AAAHH! WHAT IS THAT THING?!'",
            "  'Honey, call the rangers! There's a BIG HAIRY CREATURE!'",
            "  'DID ANYONE ELSE SEE THAT?! THAT WAS NOT A PERSON!'",
            "  'SECURITY! SECURITY! THERE'S A MONSTER HERE!'",
        ]
        self.log(random.choice(reactions))
        self.log("  You scramble to hide! Lost some time...")
        self.player.hunger -= 5
        self.player.stealth = max(10, self.player.stealth - 5)

    def take(self, item_name):
        """Pick up an item from the current location."""
        loc = self.current_location()
        item_name = item_name.lower().replace(" ", "_")

        found_id = None
        for item_id in loc.items:
            if item_id == item_name or self.all_items.get(item_id, None) and \
               self.all_items[item_id].name.lower().replace(" ", "_") == item_name:
                found_id = item_id
                break

        if not found_id and item_name:
            for item_id in loc.items:
                if item_id in self.all_items and item_name in item_id:
                    found_id = item_id
                    break

        if not found_id:
            self.log(f"  There's no '{item_name.replace('_', ' ')}' here to take.")
            return False

        item = self.all_items.get(found_id)
        if not item:
            self.log("  You can't take that.")
            return False

        loc.items.remove(found_id)
        self.player.inventory.append(found_id)
        self.log(f"  You grabbed the {item.name}! {item.description}")
        if loc.danger_level > 1:
            self.player.items_stolen += 1
            self.log("  (Stolen item! How sneaky...)")
        return True

    def drop(self, item_name):
        """Drop an item from inventory."""
        item_name = item_name.lower().replace(" ", "_")
        found_id = self._find_inventory_item(item_name)
        if not found_id:
            self.log(f"  You don't have '{item_name.replace('_', ' ')}'.")
            return False
        self.player.inventory.remove(found_id)
        self.current_location().items.append(found_id)
        self.log(f"  You dropped the {self.all_items[found_id].name}.")
        return True

    def eat(self, item_name):
        """Eat a food item."""
        item_name = item_name.lower().replace(" ", "_")
        found_id = self._find_inventory_item(item_name)
        if not found_id:
            self.log(f"  You don't have '{item_name.replace('_', ' ')}'.")
            return False
        item = self.all_items[found_id]
        if item.item_type != ItemType.FOOD:
            self.log(f"  You can't eat the {item.name}! (Well, you COULD, but you shouldn't.)")
            return False
        self.player.inventory.remove(found_id)
        old_hunger = self.player.hunger
        self.player.hunger = min(self.player.max_hunger, self.player.hunger + item.hunger_restore)
        gained = self.player.hunger - old_hunger
        self.log(f"  *MUNCH MUNCH MUNCH*")
        self.log(f"  You devour the {item.name}! (+{gained} hunger)")
        if item.hunger_restore >= 40:
            self.log("  That was DELICIOUS! You feel fully energized!")
        elif item.hunger_restore >= 20:
            self.log("  Mmm, tasty! That hit the spot.")
        else:
            self.log("  A small snack, but every bit helps!")
        return True

    def equip(self, item_name):
        """Equip a disguise."""
        item_name = item_name.lower().replace(" ", "_")
        found_id = self._find_inventory_item(item_name)
        if not found_id:
            self.log(f"  You don't have '{item_name.replace('_', ' ')}'.")
            return False
        item = self.all_items[found_id]
        if item.item_type != ItemType.DISGUISE:
            self.log(f"  You can't wear the {item.name} as a disguise!")
            return False
        if self.player.equipped_disguise_item:
            self.log(f"  You take off the {self.player.equipped_disguise_item.name}.")
        self.player.equipped_disguise_item = item
        self.player.current_disguise = item.disguise
        self.log(f"  You put on the {item.name}!")
        self.log(f"  Disguise: {item.disguise.value.replace('_', ' ').title()}")
        self.log(f"  Stealth bonus: +{item.stealth_bonus}")
        self.player.stealth = min(100, 50 + item.stealth_bonus)
        return True

    def unequip(self):
        """Remove current disguise."""
        if self.player.current_disguise == Disguise.NONE:
            self.log("  You're already in full sasquatch mode!")
            return False
        self.log(f"  You rip off the {self.player.equipped_disguise_item.name}!")
        self.log("  Ahh, much more comfortable as a natural sasquatch.")
        self.player.equipped_disguise_item = None
        self.player.current_disguise = Disguise.NONE
        self.player.stealth = 50
        return True

    def inventory(self):
        """Show inventory."""
        if not self.player.inventory:
            self.log("  Your inventory is empty. Time to go foraging!")
            return
        self.log("\n  === INVENTORY ===")
        item_counts = {}
        for item_id in self.player.inventory:
            item = self.all_items.get(item_id)
            if item:
                if item.name in item_counts:
                    item_counts[item.name] = (item_counts[item.name][0] + 1, item)
                else:
                    item_counts[item.name] = (1, item)
        for name, (count, item) in item_counts.items():
            count_str = f" x{count}" if count > 1 else ""
            type_str = f"[{item.item_type.value}]"
            self.log(f"    {name}{count_str} {type_str} - {item.description}")
        self.log(f"\n  Total items: {len(self.player.inventory)}")

    def search(self, spot_name=None):
        """Search a spot in the current location."""
        loc = self.current_location()
        if not loc.searchable_spots:
            self.log("  Nothing interesting to search here.")
            return

        if spot_name:
            spot_name = spot_name.lower().replace(" ", "_")
            if spot_name not in loc.searchable_spots:
                close = [s for s in loc.searchable_spots if spot_name in s]
                if close:
                    spot_name = close[0]
                else:
                    self.log(f"  No spot called '{spot_name.replace('_', ' ')}' here.")
                    self.log(f"  Try: {', '.join(s.replace('_', ' ') for s in loc.searchable_spots)}")
                    return
        else:
            spot_name = random.choice(loc.searchable_spots)

        self.log(f"  You search the {spot_name.replace('_', ' ')}...")
        self.player.hunger -= 1
        self._advance_time()

        # Special search results based on location
        finds = self._get_search_result(loc.location_id, spot_name)
        if finds:
            for item_id in finds:
                if item_id in self.all_items:
                    self.player.inventory.append(item_id)
                    self.log(f"  Found: {self.all_items[item_id].name}! {self.all_items[item_id].description}")
                else:
                    self.log(f"  {item_id}")
        else:
            nothing_msgs = [
                "  Nothing here... just dirt and leaves.",
                "  Empty! Someone already picked this spot clean.",
                "  You find nothing but your own disappointment.",
                "  Nope! Better luck elsewhere.",
                "  Just some bugs. You eat a couple. (+1 hunger)",
            ]
            msg = random.choice(nothing_msgs)
            self.log(msg)
            if "bugs" in msg:
                self.player.hunger = min(self.player.max_hunger, self.player.hunger + 1)

    def _get_search_result(self, location_id, spot_name):
        """Return items found at a search spot. Some are guaranteed, some random."""
        guaranteed = {
            ("berry_bushes", "berry_bush_1"): ["berries"],
            ("berry_bushes", "berry_bush_2"): ["berries"],
            ("berry_bushes", "bee_hive"): ["honey"],
            ("deep_forest", "mushroom_patch"): ["mushroom"],
            ("ranger_station", "donut_box"): ["donut"],
            ("hidden_grove", "hidden_cache"): ["shiny_rock", "berries"],
            ("campsite_a", "blue_cooler"): ["sandwich"],
            ("campsite_a", "picnic_table"): ["apple", "pizza_slice"],
            ("campsite_a", "grill"): ["burger"],
            ("campsite_b", "smoky_grill"): ["steak"],
            ("campsite_b", "teen_backpack"): ["energy_drink"],
            ("fishing_lake", "tackle_box"): ["fishing_rod"],
            ("golf_course", "snack_cart"): ["sandwich", "energy_drink"],
        }

        key = (location_id, spot_name)
        if key in guaranteed:
            result = guaranteed.pop(key)
            return result

        # Random finds
        if random.random() < 0.4:
            random_finds = {
                "campground_entrance": ["pinecone", "apple"],
                "campsite_a": ["sandwich", "apple"],
                "campsite_b": ["pizza_slice", "energy_drink"],
                "parking_lot": ["lost_wallet", "pinecone"],
                "town_square": ["pinecone", "lost_wallet"],
                "gas_station": ["energy_drink"],
                "deep_forest": ["mushroom", "shiny_rock"],
                "golf_course": ["shiny_rock", "pinecone"],
                "marina": ["fish_raw"],
                "island": ["antique_coin", "shiny_rock"],
            }
            pool = random_finds.get(location_id, ["pinecone"])
            return [random.choice(pool)]
        return None

    def talk(self, npc_name=None):
        """Talk to an NPC."""
        loc = self.current_location()
        npcs_here = [n for n in self.npcs.values() if n.location_id == loc.location_id]

        if not npcs_here:
            self.log("  There's nobody here to talk to. Just trees. And bugs.")
            return

        npc = None
        if npc_name:
            npc_name = npc_name.lower()
            for n in npcs_here:
                if npc_name in n.name.lower():
                    npc = n
                    break
        if not npc:
            npc = npcs_here[0]

        self.log(f"\n  You approach {npc.name}...")

        # Check for quest dialogue
        if npc.gives_quest and npc.gives_quest in self.quests:
            quest = self.quests[npc.gives_quest]
            if quest.completed and "quest_complete" in npc.dialogue:
                self.log(f'  {npc.name}: "{random.choice(npc.dialogue["quest_complete"])}"')
                return
            elif npc.gives_quest not in self.player.quests_active and \
                 npc.gives_quest not in self.player.quests_completed:
                if "quest" in npc.dialogue:
                    for line in npc.dialogue["quest"]:
                        self.log(f'  {npc.name}: "{line}"')
                    self._accept_quest(npc.gives_quest)
                    return

        # Default dialogue
        if "default" in npc.dialogue:
            self.log(f'  {npc.name}: "{random.choice(npc.dialogue["default"])}"')

    def _accept_quest(self, quest_id):
        """Accept a quest."""
        if quest_id in self.player.quests_active:
            return
        quest = self.quests[quest_id]
        if quest.prerequisite and quest.prerequisite not in self.player.quests_completed:
            self.log(f"\n  (You need to complete '{self.quests[quest.prerequisite].name}' first.)")
            return
        self.player.quests_active.append(quest_id)
        self.log(f"\n  ** NEW QUEST: {quest.name} **")
        self.log(f"  {quest.description}")
        for i, step in enumerate(quest.steps):
            self.log(f"    {i+1}. {step}")

    def complete_quest(self, quest_id):
        """Complete a quest and give rewards."""
        if quest_id not in self.player.quests_active:
            return
        quest = self.quests[quest_id]
        quest.completed = True
        self.player.quests_active.remove(quest_id)
        self.player.quests_completed.append(quest_id)

        self.log(f"\n  ** QUEST COMPLETE: {quest.name}! **")
        if quest.reward_money > 0:
            self.player.money += quest.reward_money
            self.log(f"  Reward: ${quest.reward_money}")
        for item_id in quest.reward_items:
            if item_id in self.all_items:
                self.player.inventory.append(item_id)
                self.log(f"  Reward: {self.all_items[item_id].name}")

    def fish(self):
        """Go fishing!"""
        has_rod = "fishing_rod" in self.player.inventory
        if not has_rod:
            self.log("  You need a Fishing Rod to fish! Check the Marina or the Fishing Lake.")
            return

        loc = self.current_location()
        if loc.location_id not in ("fishing_lake", "marina", "island"):
            self.log("  There's nowhere to fish here! Try the Fishing Lake or Marina.")
            return

        self.log("\n  You cast your line into the water...")
        self.log("  ...")
        self.player.hunger -= 3
        self._advance_time()

        skill = self.player.skills["fishing"]
        catch_chance = 40 + (skill * 10)
        roll = random.randint(1, 100)

        if roll <= catch_chance:
            self.player.inventory.append("fish_raw")
            self.player.fish_caught += 1
            self.player.skills["fishing"] = min(10, skill + 1)
            size = random.choice(["small", "medium", "nice", "huge", "MASSIVE"])
            self.log(f"  You caught a {size} fish!")
            self.log(f"  +1 Raw Fish added to inventory!")
            self.log(f"  Fishing skill: {self.player.skills['fishing']}/10")
        else:
            self.log("  The fish got away! Better luck next time.")
            if random.random() < 0.3:
                self.log("  ...but you found something shiny in the shallows!")
                self.player.inventory.append("shiny_rock")

    def cook(self, item_name=None):
        """Cook raw fish at a campsite or cave."""
        loc = self.current_location()
        cook_locations = ["sasquatch_cave", "campsite_a", "campsite_b"]
        if loc.location_id not in cook_locations:
            self.log("  You need a fire to cook! Try your cave or a campsite.")
            return

        if "fish_raw" not in self.player.inventory:
            self.log("  You don't have any raw fish to cook!")
            return

        self.player.inventory.remove("fish_raw")
        self.player.inventory.append("fish_cooked")
        skill = self.player.skills["cooking"]
        self.player.skills["cooking"] = min(10, skill + 1)
        self.log("  *sizzle sizzle*")
        self.log("  You grilled the fish to perfection!")
        self.log(f"  Raw Fish -> Grilled Fish! Cooking skill: {self.player.skills['cooking']}/10")

    def buy(self, item_name):
        """Buy from a trading NPC."""
        loc = self.current_location()
        npcs_here = [n for n in self.npcs.values()
                     if n.location_id == loc.location_id and n.can_trade]
        if not npcs_here:
            self.log("  There's nobody here to buy from.")
            return

        npc = npcs_here[0]
        item_name = item_name.lower().replace(" ", "_")
        found_id = None
        for item_id in npc.inventory:
            if item_id == item_name or (item_id in self.all_items and
               item_name in item_id):
                found_id = item_id
                break

        if not found_id:
            self.log(f"  {npc.name} doesn't have that for sale.")
            self.log(f"  Available: {', '.join(self.all_items[i].name for i in npc.inventory if i in self.all_items)}")
            return

        item = self.all_items[found_id]
        if self.player.money < item.value:
            self.log(f"  The {item.name} costs ${item.value}, but you only have ${self.player.money}!")
            return

        self.player.money -= item.value
        self.player.inventory.append(found_id)
        self.log(f"  You bought {item.name} for ${item.value}!")
        self.log(f"  Remaining money: ${self.player.money}")

    def sell(self, item_name):
        """Sell an item to a trading NPC."""
        loc = self.current_location()
        npcs_here = [n for n in self.npcs.values()
                     if n.location_id == loc.location_id and n.can_trade]
        if not npcs_here:
            self.log("  There's nobody here to sell to.")
            return

        item_name = item_name.lower().replace(" ", "_")
        found_id = self._find_inventory_item(item_name)
        if not found_id:
            self.log(f"  You don't have '{item_name.replace('_', ' ')}' to sell.")
            return

        item = self.all_items[found_id]
        sell_price = max(1, item.value // 2)
        self.player.inventory.remove(found_id)
        self.player.money += sell_price
        self.log(f"  You sold {item.name} for ${sell_price}!")
        self.log(f"  Money: ${self.player.money}")

    def scare(self):
        """Scare action - used for bear quest and scaring campers."""
        loc = self.current_location()
        self.log("\n  You stand up tall, raise your arms, and let out a mighty...")
        self.log("  RRROOOOAAARRR!!!")
        self.log("  *trees shake, birds scatter*")

        if loc.location_id == "campsite_b" and "bear_patrol" in self.player.quests_active and not self.bear_chased:
            self.bear_chased = True
            self.log("\n  The bear turns, sees an even BIGGER creature, and RUNS AWAY!")
            self.log("  Bear: *panicked bear noises*")
            self.log("  The campers cheer! (From a safe distance)")
            self.log("\n  Now return to Ranger Rick to complete the quest!")
            return

        if loc.danger_level > 0 and self.player.current_disguise == Disguise.NONE:
            self.log("  Everyone in the area PANICS and runs away!")
            self.log("  The area is temporarily clear... but rangers will come soon.")
            # Drop random items from fleeing NPCs
            if random.random() < 0.5:
                dropped = random.choice(["sandwich", "apple", "energy_drink", "pizza_slice"])
                loc.items.append(dropped)
                self.log(f"  Someone dropped a {self.all_items[dropped].name} while fleeing!")
        else:
            self.log("  ...nothing happens. Maybe save that for when you really need it.")

    def sleep(self):
        """Sleep to advance to the next day."""
        if self.player.current_location != "sasquatch_cave":
            self.log("  You can only sleep in your cave! Head back home first.")
            return
        self.player.day += 1
        self.player.time_of_day = TimeOfDay.MORNING
        self.player.hunger = max(0, self.player.hunger - 10)
        self.player.stealth = 50
        if self.player.equipped_disguise_item:
            self.player.stealth = min(100, 50 + self.player.equipped_disguise_item.stealth_bonus)
        self.weather = random.choice(list(Weather))
        self._respawn_items()
        self.log(f"\n  Zzzzz... *snore* ...zzzzz...")
        self.log(f"  You wake up on Day {self.player.day}. {self.weather.value.title()} today!")
        if self.player.hunger < 30:
            self.log("  Your stomach growls loudly. Better find some food!")

    def _respawn_items(self):
        """Respawn some items in the world each new day."""
        respawns = {
            "berry_bushes": ["berries", "berries"],
            "deep_forest": ["mushroom"],
            "campsite_a": ["apple", "sandwich"],
            "campsite_b": ["pizza_slice"],
            "snack_bar": ["donut"],
            "forest_path": ["pinecone"],
        }
        for loc_id, items in respawns.items():
            if loc_id in self.locations:
                for item_id in items:
                    if item_id not in self.locations[loc_id].items:
                        self.locations[loc_id].items.append(item_id)

    def quests_status(self):
        """Show quest status."""
        self.log("\n  === QUESTS ===")
        if not self.player.quests_active and not self.player.quests_completed:
            self.log("  No quests yet! Talk to NPCs to find adventures.")
            return
        if self.player.quests_active:
            self.log("\n  Active Quests:")
            for qid in self.player.quests_active:
                quest = self.quests[qid]
                self.log(f"    [{qid}] {quest.name}: {quest.description}")
                step = min(quest.current_step, len(quest.steps) - 1)
                self.log(f"      Current: {quest.steps[step]}")
        if self.player.quests_completed:
            self.log("\n  Completed:")
            for qid in self.player.quests_completed:
                quest = self.quests[qid]
                self.log(f"    [DONE] {quest.name}")

    def skills_status(self):
        """Show skills."""
        self.log("\n  === SKILLS ===")
        for skill, level in self.player.skills.items():
            bar = "#" * level + "." * (10 - level)
            self.log(f"    {skill.title():12s} [{bar}] {level}/10")

    def stats(self):
        """Show detailed stats."""
        self.log("\n  === SASQUATCH STATS ===")
        self.log(f"  Days survived: {self.player.day}")
        self.log(f"  Times spotted: {self.player.times_caught}")
        self.log(f"  Items stolen: {self.player.items_stolen}")
        self.log(f"  Fish caught: {self.player.fish_caught}")
        self.log(f"  Money earned: ${self.player.money}")
        self.log(f"  Locations discovered: {len(self.player.discovered_locations)}/{len(self.locations)}")
        self.log(f"  Quests completed: {len(self.player.quests_completed)}/{len(self.quests)}")

    def map_view(self):
        """Show an ASCII world map."""
        has_map = "map" in self.player.inventory
        self.log("\n  === PINE VALLEY MAP ===")
        if not has_map:
            self.log("  (Get a Park Map for a better view!)\n")

        curr = self.player.current_location
        def m(loc_id, name):
            if loc_id == curr:
                return f"[*{name}*]"
            elif loc_id in self.player.discovered_locations:
                return f" {name} "
            else:
                return " ?????? "

        self.log(f"""
                {m("sasquatch_cave", "CAVE")}
                     |
    {m("deep_forest", "DEEP FOREST")} -- {m("forest_path", "FOREST PATH")} -- {m("berry_bushes", "BERRIES")}
                     |                         |
    {m("parking_lot", "PARKING")} -- {m("campground_entrance", "CAMP ENTRANCE")} -- {m("fishing_lake", "LAKE")}
         |               |                         |
         |     {m("campsite_a", "CAMP A")} -- {m("campsite_b", "CAMP B")}   {m("marina", "MARINA")} -- {m("island", "ISLAND")}
         |          |              |
         |     {m("snack_bar", "SNACK BAR")} -- {m("ranger_station", "RANGER STN")}
         |                              |
    {m("golf_course_entrance", "GOLF")} -- {m("main_road", "MAIN ROAD")}
         |                              |
    {m("golf_course", "COURSE")} -- {m("town_square", "TOWN SQUARE")}
         |               |          |
    {m("golf_clubhouse", "CLUBHOUSE")}  {m("general_store", "STORE")}  {m("restaurant", "RESTAURANT")}
                                     |
                              {m("gas_station", "GAS STATION")}
""")

    def check_quest_completion(self):
        """Check if any quest conditions are met."""
        # Bear Patrol
        if "bear_patrol" in self.player.quests_active and self.bear_chased:
            if self.player.current_location == "ranger_station":
                self.complete_quest("bear_patrol")
                self.log("  Ranger Rick: 'You're my hero! Here's your reward!'")

        # Lucky Lure
        if "lucky_lure" in self.player.quests_active:
            if self.player.current_location == "marina":
                self.complete_quest("lucky_lure")
                self.log("  Old Pete: 'My lucky lure! Well, here's that fishing rod!'")

        # Chef Ingredients
        if "chef_ingredients" in self.player.quests_active:
            fish_count = self.player.inventory.count("fish_raw")
            mush_count = self.player.inventory.count("mushroom")
            if fish_count >= 3 and mush_count >= 2 and self.player.current_location == "restaurant":
                for _ in range(3):
                    self.player.inventory.remove("fish_raw")
                for _ in range(2):
                    self.player.inventory.remove("mushroom")
                self.complete_quest("chef_ingredients")

        # Lost Coin
        if "lost_coin" in self.player.quests_active:
            if "antique_coin" in self.player.inventory and self.player.current_location == "golf_clubhouse":
                self.player.inventory.remove("antique_coin")
                self.complete_quest("lost_coin")

        # Main Story - The Great Feast
        if "main_story" in self.player.quests_active:
            if self.player.current_location == "sasquatch_cave":
                needed = ["steak", "honey", "fish_cooked", "picnic_basket", "berries", "mushroom"]
                has_all = all(item in self.player.inventory for item in needed)
                if has_all:
                    for item in needed:
                        self.player.inventory.remove(item)
                    self.complete_quest("main_story")
                    self.game_won = True
                    self._show_victory()

    def _show_victory(self):
        """Show the victory screen!"""
        self.log("""
  ╔══════════════════════════════════════════════════╗
  ║                                                  ║
  ║          YOU DID IT! THE GREAT FEAST!             ║
  ║                                                  ║
  ║      You've prepared the ultimate Sasquatch       ║
  ║      dinner party! The finest foods from all      ║
  ║      across Pine Valley are spread out on a       ║
  ║      big flat rock in your cave.                  ║
  ║                                                  ║
  ║      You sit down, crack your knuckles,           ║
  ║      and dig in...                                ║
  ║                                                  ║
  ║      *MUNCH MUNCH MUNCH MUNCH MUNCH*              ║
  ║                                                  ║
  ║      It's the best meal you've ever had.          ║
  ║      Life is good when you're a Sneaky            ║
  ║      Sasquatch.                                   ║
  ║                                                  ║
  ║              ~ THE END ~                          ║
  ║                                                  ║
  ║      (But feel free to keep exploring!)           ║
  ║                                                  ║
  ╚══════════════════════════════════════════════════╝
""")
        self.stats()

    def _find_inventory_item(self, name):
        """Find an item in inventory by partial name match."""
        name = name.lower().replace(" ", "_")
        for item_id in self.player.inventory:
            if item_id == name:
                return item_id
        for item_id in self.player.inventory:
            if name in item_id:
                return item_id
        for item_id in self.player.inventory:
            if item_id in self.all_items and name in self.all_items[item_id].name.lower():
                return item_id
        return None

    def _advance_time(self):
        """Advance time of day."""
        order = [TimeOfDay.DAWN, TimeOfDay.MORNING, TimeOfDay.AFTERNOON,
                 TimeOfDay.EVENING, TimeOfDay.NIGHT]
        idx = order.index(self.player.time_of_day)
        if idx < len(order) - 1:
            self.player.time_of_day = order[idx + 1]
        else:
            self.player.time_of_day = TimeOfDay.NIGHT
            self.log("  It's getting very late... you should head back to your cave to sleep.")

    def _check_hunger(self):
        """Check hunger status."""
        if self.player.hunger <= 0:
            self.player.hunger = 0
            self.log("\n  !! You're STARVING! Find food quickly or you'll pass out! !!")
            if random.random() < 0.3:
                self.log("  You're so hungry you passed out...")
                self.log("  *You wake up back at your cave*")
                self.player.current_location = "sasquatch_cave"
                self.player.hunger = 20
                self.player.day += 1
                self.player.time_of_day = TimeOfDay.MORNING
        elif self.player.hunger <= 20:
            self.log("  *stomach growls loudly* You're getting really hungry!")
        elif self.player.hunger <= 40:
            self.log("  You're feeling a bit peckish...")

    def _random_events(self):
        """Trigger random events."""
        roll = random.randint(1, 100)
        if roll <= 5:
            events = [
                "  A deer watches you curiously from behind a tree.",
                "  You hear an owl hooting somewhere above.",
                "  A cool breeze rustles through the trees. Refreshing!",
                "  You find a shiny penny on the ground! (+$1)",
                "  A butterfly lands on your nose. Adorable!",
                "  You step on a pinecone. Ouch!",
            ]
            event = random.choice(events)
            self.log(f"\n  ~ {event}")
            if "penny" in event:
                self.player.money += 1

    def save_game(self, filename="savegame.json"):
        """Save the game to a file."""
        save_data = {
            "player": {
                "hunger": self.player.hunger,
                "money": self.player.money,
                "stealth": self.player.stealth,
                "reputation": self.player.reputation,
                "current_location": self.player.current_location,
                "current_disguise": self.player.current_disguise.value,
                "inventory": self.player.inventory,
                "quests_active": self.player.quests_active,
                "quests_completed": self.player.quests_completed,
                "skills": self.player.skills,
                "day": self.player.day,
                "time_of_day": self.player.time_of_day.value,
                "times_caught": self.player.times_caught,
                "items_stolen": self.player.items_stolen,
                "fish_caught": self.player.fish_caught,
                "discovered_locations": self.player.discovered_locations,
            },
            "world": {
                "bear_chased": self.bear_chased,
                "game_won": self.game_won,
                "weather": self.weather.value,
            },
        }
        filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), filename)
        with open(filepath, "w") as f:
            json.dump(save_data, f, indent=2)
        self.log(f"  Game saved to {filename}!")

    def load_game(self, filename="savegame.json"):
        """Load the game from a file."""
        filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), filename)
        if not os.path.exists(filepath):
            self.log("  No save file found!")
            return False
        with open(filepath) as f:
            save_data = json.load(f)
        p = save_data["player"]
        self.player.hunger = p["hunger"]
        self.player.money = p["money"]
        self.player.stealth = p["stealth"]
        self.player.reputation = p["reputation"]
        self.player.current_location = p["current_location"]
        self.player.current_disguise = Disguise(p["current_disguise"])
        self.player.inventory = p["inventory"]
        self.player.quests_active = p["quests_active"]
        self.player.quests_completed = p["quests_completed"]
        self.player.skills = p["skills"]
        self.player.day = p["day"]
        self.player.time_of_day = TimeOfDay(p["time_of_day"])
        self.player.times_caught = p["times_caught"]
        self.player.items_stolen = p["items_stolen"]
        self.player.fish_caught = p["fish_caught"]
        self.player.discovered_locations = p["discovered_locations"]
        w = save_data["world"]
        self.bear_chased = w["bear_chased"]
        self.game_won = w["game_won"]
        self.weather = Weather(w["weather"])
        self.log("  Game loaded!")
        self.look()
        return True

    def play_golf(self):
        """Play a round of mini-golf."""
        loc = self.current_location()
        if loc.location_id != "golf_course":
            self.log("  You can't play golf here! Head to the Golf Course.")
            return

        has_club = "golf_club" in self.player.inventory
        if not has_club:
            self.log("  You need a Golf Club to play! Find one on the course.")
            return

        self.log("\n  === SASQUATCH GOLF ===")
        self.log("  You step up to the tee...")

        skill = self.player.skills["golf"]
        total_score = 0
        par = 3

        for hole in range(1, 4):
            self.log(f"\n  --- Hole {hole} (Par {par}) ---")
            strokes = 0
            distance = random.randint(80, 150)
            self.log(f"  Distance to hole: {distance} yards")

            while distance > 0 and strokes < 8:
                power = random.randint(20, 60) + (skill * 5)
                accuracy = random.randint(-20, 20)
                distance = max(0, distance - power + abs(accuracy))
                strokes += 1
                if distance > 0:
                    self.log(f"    Stroke {strokes}: *WHACK* ...{distance} yards remaining")
                else:
                    self.log(f"    Stroke {strokes}: *WHACK* ...IT'S IN THE HOLE!")

            score = strokes - par
            score_name = {-2: "EAGLE!", -1: "Birdie!", 0: "Par", 1: "Bogey",
                         2: "Double Bogey"}.get(score, "...yikes")
            self.log(f"  {score_name} ({strokes} strokes)")
            total_score += strokes

        self.log(f"\n  Final Score: {total_score} ({total_score - 9:+d})")
        self.player.skills["golf"] = min(10, skill + 1)
        self.player.hunger -= 5
        self._advance_time()

        if total_score <= 10:
            prize = random.randint(20, 50)
            self.player.money += prize
            self.log(f"  Great game! You won ${prize}!")
        self.log(f"  Golf skill: {self.player.skills['golf']}/10")

    def play_arcade(self):
        """Play the arcade game at the gas station."""
        loc = self.current_location()
        if loc.location_id != "gas_station":
            self.log("  There's no arcade machine here.")
            return
        if self.player.money < 1:
            self.log("  The arcade costs $1 to play. You're broke!")
            return

        self.player.money -= 1
        self.log("\n  === SASQUATCH SMASH - ARCADE GAME ===")
        self.log("  Guide Sasquatch through the obstacle course!")
        self.log("  (The game plays automatically based on your skills)\n")

        score = 0
        obstacles = ["log", "river", "ranger", "tourist", "bear", "fallen tree", "mud pit"]
        for round_num in range(1, 6):
            obstacle = random.choice(obstacles)
            skill_check = random.randint(1, 20) + self.player.skills["sneaking"]
            if skill_check >= 12:
                points = random.randint(100, 300)
                score += points
                self.log(f"  Round {round_num}: A {obstacle}! You dodge it! +{points} pts")
            else:
                self.log(f"  Round {round_num}: A {obstacle}! CRASH! Game over at round {round_num}!")
                break

        self.log(f"\n  FINAL SCORE: {score}")
        if score >= 1000:
            self.log("  NEW HIGH SCORE! Dave looks impressed!")
            prize = 10
            self.player.money += prize
            self.log(f"  Prize: ${prize}!")
        elif score >= 500:
            self.log("  Not bad! Dave nods approvingly.")
        else:
            self.log("  Dave: 'Better luck next time, buddy.'")

    def race(self):
        """Race against an NPC."""
        loc = self.current_location()
        if loc.location_id not in ("forest_path", "main_road"):
            self.log("  You can't race here. Try the Forest Path or Main Road!")
            return

        self.log("\n  === SASQUATCH SPRINT ===")
        self.log("  A challenger appears! Race to the finish!")
        self.log("  Mashing buttons... er, running as fast as you can!\n")

        player_speed = random.randint(50, 100) + self.player.skills["sneaking"] * 3
        opponent_speed = random.randint(60, 95)

        for meter in range(0, 101, 20):
            p_pos = min(100, int(meter * player_speed / 100))
            o_pos = min(100, int(meter * opponent_speed / 100))
            p_bar = "S" + "=" * (p_pos // 5) + ">" + " " * (20 - p_pos // 5)
            o_bar = "R" + "=" * (o_pos // 5) + ">" + " " * (20 - o_pos // 5)
            self.log(f"  You: [{p_bar}]")
            self.log(f"  NPC: [{o_bar}]")
            self.log("")

        if player_speed > opponent_speed:
            self.log("  YOU WIN! *victory roar*")
            prize = random.randint(10, 30)
            self.player.money += prize
            self.player.races_won += 1
            self.log(f"  Prize: ${prize}!")
        else:
            self.log("  You lost! The opponent crosses the finish line first.")
            self.log("  Better luck next time!")

        self.player.hunger -= 8
        self._advance_time()
