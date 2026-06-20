#!/usr/bin/env python3
"""Sneaky Sasquatch Adventure - A single-file text adventure game.
Copy this file anywhere and run it with: python sneaky_sasquatch.py
"""

import random
import json
import os
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ============================================================================
# MODELS
# ============================================================================

class ItemType(Enum):
    FOOD = "food"
    DISGUISE = "disguise"
    TOOL = "tool"
    KEY_ITEM = "key_item"
    JUNK = "junk"


class Disguise(Enum):
    NONE = "none"
    HUMAN = "human_clothes"
    RANGER = "ranger_uniform"
    BUSINESS = "business_suit"
    GOLF = "golf_outfit"
    CHEF = "chef_outfit"


class TimeOfDay(Enum):
    DAWN = "dawn"
    MORNING = "morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"
    NIGHT = "night"


class Weather(Enum):
    SUNNY = "sunny"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    FOGGY = "foggy"


@dataclass
class Item:
    name: str
    item_type: ItemType
    description: str
    value: int = 0
    hunger_restore: int = 0
    stealth_bonus: int = 0
    disguise: Optional[Disguise] = None
    stackable: bool = True


@dataclass
class NPC:
    name: str
    description: str
    location_id: str
    dialogue: dict = field(default_factory=dict)
    gives_quest: Optional[str] = None
    suspicion_level: int = 0
    can_trade: bool = False
    inventory: list = field(default_factory=list)
    schedule: dict = field(default_factory=dict)


@dataclass
class Location:
    location_id: str
    name: str
    description: str
    connections: dict = field(default_factory=dict)
    items: list = field(default_factory=list)
    npcs: list = field(default_factory=list)
    requires_disguise: Optional[Disguise] = None
    danger_level: int = 0
    searchable_spots: list = field(default_factory=list)
    ascii_art: str = ""
    visited: bool = False


@dataclass
class Quest:
    quest_id: str
    name: str
    description: str
    steps: list = field(default_factory=list)
    current_step: int = 0
    completed: bool = False
    reward_money: int = 0
    reward_items: list = field(default_factory=list)
    prerequisite: Optional[str] = None


@dataclass
class Player:
    hunger: int = 100
    max_hunger: int = 100
    money: int = 0
    stealth: int = 50
    reputation: int = 0
    current_location: str = "sasquatch_cave"
    current_disguise: Disguise = Disguise.NONE
    inventory: list = field(default_factory=list)
    equipped_disguise_item: Optional[Item] = None
    quests_active: list = field(default_factory=list)
    quests_completed: list = field(default_factory=list)
    skills: dict = field(default_factory=lambda: {
        "sneaking": 1, "fishing": 1, "cooking": 1, "driving": 1, "golf": 1,
    })
    day: int = 1
    time_of_day: TimeOfDay = TimeOfDay.MORNING
    times_caught: int = 0
    items_stolen: int = 0
    fish_caught: int = 0
    races_won: int = 0
    discovered_locations: list = field(default_factory=lambda: ["sasquatch_cave"])


# ============================================================================
# ITEMS
# ============================================================================

def get_all_items():
    return {
        "apple": Item("Apple", ItemType.FOOD, "A crispy red apple. Smells delicious!", 2, hunger_restore=10),
        "sandwich": Item("Sandwich", ItemType.FOOD, "A camper's turkey sandwich. Still fresh!", 5, hunger_restore=25),
        "pizza_slice": Item("Pizza Slice", ItemType.FOOD, "A cheesy slice of pepperoni pizza.", 4, hunger_restore=20),
        "donut": Item("Donut", ItemType.FOOD, "A glazed donut from the ranger station.", 3, hunger_restore=15),
        "fish_raw": Item("Raw Fish", ItemType.FOOD, "A freshly caught trout. Could be cooked...", 8, hunger_restore=15),
        "fish_cooked": Item("Grilled Fish", ItemType.FOOD, "Perfectly grilled trout. Smells amazing!", 15, hunger_restore=40),
        "berries": Item("Wild Berries", ItemType.FOOD, "A handful of wild blueberries from the forest.", 1, hunger_restore=8),
        "burger": Item("Burger", ItemType.FOOD, "A big juicy cheeseburger from the snack bar.", 8, hunger_restore=35),
        "energy_drink": Item("Energy Drink", ItemType.FOOD, "A can of SASQ Energy. Boosts your stealth!", 5, hunger_restore=5),
        "picnic_basket": Item("Picnic Basket", ItemType.FOOD, "A whole picnic basket! The motherlode!", 20, hunger_restore=60),
        "mushroom": Item("Forest Mushroom", ItemType.FOOD, "A tasty-looking mushroom from the deep forest.", 3, hunger_restore=12),
        "honey": Item("Honey", ItemType.FOOD, "Golden honey from a bee hive. Worth the stings!", 10, hunger_restore=30),
        "steak": Item("Steak", ItemType.FOOD, "A premium cut from the restaurant. Sizzling!", 25, hunger_restore=50),
        "human_clothes": Item("Human Clothes", ItemType.DISGUISE, "A flannel shirt, jeans, and a big hat. Classic human look.", 25, stealth_bonus=20, disguise=Disguise.HUMAN),
        "ranger_uniform": Item("Ranger Uniform", ItemType.DISGUISE, "An official park ranger uniform. Opens many doors.", 50, stealth_bonus=35, disguise=Disguise.RANGER),
        "business_suit": Item("Business Suit", ItemType.DISGUISE, "A fancy suit and tie. Look like a real professional!", 75, stealth_bonus=30, disguise=Disguise.BUSINESS),
        "golf_outfit": Item("Golf Outfit", ItemType.DISGUISE, "Plaid pants and a polo. Fore!", 40, stealth_bonus=25, disguise=Disguise.GOLF),
        "chef_outfit": Item("Chef Outfit", ItemType.DISGUISE, "A chef's hat and apron. Access to kitchens!", 35, stealth_bonus=25, disguise=Disguise.CHEF),
        "fishing_rod": Item("Fishing Rod", ItemType.TOOL, "A sturdy fishing rod. Time to catch some dinner!", 30, stackable=False),
        "map": Item("Park Map", ItemType.TOOL, "A detailed map of the national park.", 5, stackable=False),
        "flashlight": Item("Flashlight", ItemType.TOOL, "A bright flashlight. Essential for nighttime sneaking.", 15, stackable=False),
        "binoculars": Item("Binoculars", ItemType.TOOL, "See things from far away. Great for scouting!", 20, stackable=False),
        "shovel": Item("Shovel", ItemType.TOOL, "A sturdy shovel. Dig up buried treasures!", 15, stackable=False),
        "golf_club": Item("Golf Club", ItemType.TOOL, "A shiny 9-iron. For the golf course, obviously.", 40, stackable=False),
        "ranger_station_key": Item("Ranger Station Key", ItemType.KEY_ITEM, "A key to the ranger station's back door.", 0, stackable=False),
        "boat_key": Item("Boat Key", ItemType.KEY_ITEM, "A key to the motorboat at the marina.", 0, stackable=False),
        "vip_pass": Item("VIP Pass", ItemType.KEY_ITEM, "An all-access VIP pass to the golf resort.", 0, stackable=False),
        "treasure_map": Item("Treasure Map", ItemType.KEY_ITEM, "An old, weathered map with an X marking a spot.", 0, stackable=False),
        "pinecone": Item("Pinecone", ItemType.JUNK, "A big pinecone. Could sell it to a craft store?", 1),
        "shiny_rock": Item("Shiny Rock", ItemType.JUNK, "An unusually shiny rock. Ooh, sparkly!", 5),
        "lost_wallet": Item("Lost Wallet", ItemType.JUNK, "Someone dropped their wallet. There's cash inside!", 25),
        "antique_coin": Item("Antique Coin", ItemType.JUNK, "A very old coin. A collector might pay good money.", 50),
    }


# ============================================================================
# WORLD MAP
# ============================================================================

def build_world():
    locations = {}

    locations["sasquatch_cave"] = Location(
        location_id="sasquatch_cave", name="Sasquatch's Cave",
        description="Your cozy cave home nestled in the mountainside. Moss covers the entrance, and inside you've got a comfy pile of leaves for a bed, some shiny rocks you've collected, and your trusty food stash (currently empty). The morning sun filters through the trees outside.",
        connections={"south": "forest_path"},
        searchable_spots=["leaf_bed", "rock_collection", "food_stash"],
        ascii_art=r"""
        __________________
       /                  \
      /    YOUR CAVE       \
     /   _______________    \
    |   |  zzz          |   |
    |   | (  _  )       |   |
    |   |  \_|_/  ~leaf~|   |
    |   |_______________|   |
    |                       |
    |  [rocks]    [stash]   |
    |_______________________|
       \|||/  \|||/  \|||/
""")

    locations["forest_path"] = Location(
        location_id="forest_path", name="Forest Path",
        description="A winding dirt path through tall pine trees. Squirrels chatter above, and you can hear a stream nearby. The scent of pine needles fills the air.",
        connections={"north": "sasquatch_cave", "south": "campground_entrance", "east": "berry_bushes", "west": "deep_forest"},
        searchable_spots=["hollow_log", "under_bush", "birds_nest"],
        ascii_art=r"""
     ^  ^  ^     ^  ^  ^
    /|\/|\/|\   /|\/|\/|\
     |  |  |     |  |  |
     |  |  | ~~~ |  |  |
    ---|-----|---|-----|---
       \  PATH  /
        \      /
         \    /
          \  /
""")

    locations["berry_bushes"] = Location(
        location_id="berry_bushes", name="Berry Bushes",
        description="A clearing with wild berry bushes everywhere! Blueberries, blackberries, and some you probably shouldn't eat. Bees buzz lazily around a large hive hanging from a nearby tree.",
        connections={"west": "forest_path", "south": "fishing_lake"},
        searchable_spots=["berry_bush_1", "berry_bush_2", "bee_hive"],
        ascii_art=r"""
    .  *  .  *  .  *  .
   (o)(o)(o)(o)(o)(o)(o)
    * Berry Bushes! *
   (o)(o)(o)(o)(o)(o)(o)
    .  *  .  *  .  *  .
        ___
       / B \   <-- BEE HIVE!
      | ZZZ |
       \___/
""")

    locations["deep_forest"] = Location(
        location_id="deep_forest", name="Deep Forest",
        description="The trees grow thick and ancient here. Shafts of light barely penetrate the canopy. Strange mushrooms grow at the base of enormous oaks. You hear something rustling deeper in the woods...",
        connections={"east": "forest_path", "north": "hidden_grove"},
        danger_level=1,
        searchable_spots=["mushroom_patch", "fallen_tree", "mysterious_hole"],
        ascii_art=r"""
    ^   ^   ^   ^   ^
   /|\ /|\ /|\ /|\ /|\
   /|\ /|\ /|\ /|\ /|\
   |||_|||_|||_|||_|||
   |  DEEP  FOREST   |
   | * mushrooms  *   |
   |    ? ? ? ?       |
   |__________________|
""")

    locations["hidden_grove"] = Location(
        location_id="hidden_grove", name="Hidden Grove",
        description="A magical hidden grove! Fireflies dance even during the day, and there's an old stone pedestal in the center with strange markings. This place feels ancient and special.",
        connections={"south": "deep_forest"},
        searchable_spots=["stone_pedestal", "firefly_tree", "hidden_cache"],
        ascii_art=r"""
      . * . * . * . *
    *  ~  HIDDEN  ~  *
    .  ~ GROVE ~     .
    *    __|__    *  *
    .   | === |   .  .
    *   | OLD |   *  *
    .   |STONE|   .  .
    *   |_____|   *  *
      * . * . * . *
""")

    locations["fishing_lake"] = Location(
        location_id="fishing_lake", name="Fishing Lake",
        description="A beautiful mountain lake with crystal clear water. Fish leap occasionally, creating ripples across the surface. There's a rickety wooden dock and a couple of boats tied up.",
        connections={"north": "berry_bushes", "west": "campground_entrance", "south": "marina"},
        searchable_spots=["under_dock", "tackle_box", "boat"],
        ascii_art=r"""
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ~  ~  FISHING  LAKE  ~  ~
    ~      ><>                ~
    ~  ><>      ><>     ><>   ~
    ~                         ~
    ~~~~~~~||_____||~~~~~~~~~~~
           | DOCK |
           |______|
""")

    locations["campground_entrance"] = Location(
        location_id="campground_entrance", name="Campground Entrance",
        description="The entrance to Pine Valley Campground. A big wooden sign reads 'WELCOME CAMPERS!' A ranger booth sits at the entrance. Your stomach growls...",
        connections={"north": "forest_path", "east": "fishing_lake", "south": "campsite_a", "west": "parking_lot"},
        danger_level=2,
        searchable_spots=["trash_can", "notice_board", "lost_and_found"],
        ascii_art=r"""
     ___________________________
    |  WELCOME TO              |
    |  PINE VALLEY CAMPGROUND! |
    |___________________________|
          |            |
    [RANGER]          [INFO]
     BOOTH            BOARD
          |            |
    ===== GATE =====
""")

    locations["campsite_a"] = Location(
        location_id="campsite_a", name="Campsite A - Family Area",
        description="A busy family campsite! Kids run around, someone's grilling burgers, and coolers sit unattended by several tents. A family is distracted playing frisbee. Their picnic table is loaded with food...",
        connections={"north": "campground_entrance", "east": "campsite_b", "south": "snack_bar"},
        danger_level=3,
        searchable_spots=["blue_cooler", "picnic_table", "unzipped_tent", "grill"],
        ascii_art=r"""
     /\      /\      /\
    /  \    /  \    /  \
   / A1 \  / A2 \  / A3 \
  /______\/______\/______\

  [cooler]  [picnic]  [grill]
    table     table

   (family playing frisbee)
""")

    locations["campsite_b"] = Location(
        location_id="campsite_b", name="Campsite B - RV Area",
        description="The RV section of the campground. Big recreational vehicles are parked in neat rows. An elderly couple naps in lawn chairs while their grill smokes away. A teenager is glued to their phone.",
        connections={"west": "campsite_a", "south": "ranger_station"},
        danger_level=2,
        searchable_spots=["rv_awning_table", "lawn_chairs", "teen_backpack", "smoky_grill"],
        ascii_art=r"""
     _________   _________
    |  ====== | |  ====== |
    |  | RV | | |  | RV | |
    |  |    | | |  |    | |
    |__|____|_| |__|____|_|

    [chairs] [grill] [table]
     zzz..    ~~~     phone
""")

    locations["snack_bar"] = Location(
        location_id="snack_bar", name="Campground Snack Bar",
        description="A small snack bar with a window counter. The menu shows burgers, hot dogs, ice cream, and drinks. There's a 'HELP WANTED' sign in the window.",
        connections={"north": "campsite_a", "east": "ranger_station"},
        searchable_spots=["dumpster", "under_counter"],
        ascii_art=r"""
     _________________________
    |    SNACK BAR            |
    |  ___________________    |
    | |  MENU            |   |
    | | Burger....$8     |   |
    | | Hot Dog...$5     |   |
    | | Ice Cream.$4     |   |
    | |__________________|   |
    |    [counter]           |
    |  HELP WANTED!          |
    |_________________________|
""")

    locations["ranger_station"] = Location(
        location_id="ranger_station", name="Ranger Station",
        description="The official Park Ranger station. Maps, wildlife posters, and emergency equipment line the walls. A box of donuts sits on the desk. There's a back room that looks interesting...",
        connections={"west": "snack_bar", "north": "campsite_b", "south": "main_road"},
        requires_disguise=Disguise.RANGER, danger_level=4,
        searchable_spots=["donut_box", "desk_drawer", "back_room", "lost_and_found_bin"],
        ascii_art=r"""
     _________________________
    |   RANGER STATION        |
    |                         |
    |  [desk]    [equipment]  |
    |  donuts!                |
    |           [back room]   |
    |           >>> LOCKED    |
    |_________________________|
    |  AUTHORIZED PERSONNEL   |
    |      ONLY               |
    |_________________________|
""")

    locations["parking_lot"] = Location(
        location_id="parking_lot", name="Parking Lot",
        description="A dusty gravel parking lot at the edge of the campground. Various cars and trucks are parked here. Someone left their car window cracked open...",
        connections={"east": "campground_entrance", "south": "main_road"},
        danger_level=2,
        searchable_spots=["open_car_window", "truck_bed", "parking_meter"],
        ascii_art=r"""
     ___   ___   ___   ___
    |CAR| |SUV| |VAN| |CAR|
    |___| |___| |___| |___|

    |CAR| |___| |TRK| |CAR|
    |___| empty  |___| |___|

    ======= EXIT ROAD =======
""")

    locations["main_road"] = Location(
        location_id="main_road", name="Main Road",
        description="The main road connecting the campground to the nearby town. Cars zoom by occasionally. A bus stop sits on one side. A sign points east to the Ranger Station and west to the Golf Course.",
        connections={"north": "parking_lot", "south": "town_square", "east": "ranger_station", "west": "golf_course_entrance"},
        danger_level=3,
        searchable_spots=["bus_stop_bench", "roadside_ditch"],
        ascii_art=r"""
    ==============================
    ------- MAIN  ROAD -----------
    ==============================

    [BUS STOP]        --> TOWN

    <-- GOLF     RANGER -->
    ==============================
""")

    locations["town_square"] = Location(
        location_id="town_square", name="Town Square",
        description="The charming town square of Pine Valley. A fountain bubbles in the center. There's a general store, a restaurant, and a gas station. You'll definitely need a disguise here!",
        connections={"north": "main_road", "east": "general_store", "west": "restaurant", "south": "gas_station"},
        requires_disguise=Disguise.HUMAN, danger_level=4,
        searchable_spots=["fountain", "park_bench", "newspaper_stand"],
        ascii_art=r"""
       PINE VALLEY TOWN
     _____________________
    |                     |
    | [STORE]  *  [FOOD]  |
    |        (   )        |
    |  ----fountain----   |
    |        (   )        |
    |          *          |
    | [GAS]        [MORE] |
    |_____________________|
""")

    locations["general_store"] = Location(
        location_id="general_store", name="General Store",
        description="A quaint general store packed with supplies. Shelves of canned goods, camping equipment, snacks, and even some clothes. The shopkeeper eyes every customer carefully.",
        connections={"west": "town_square"},
        requires_disguise=Disguise.HUMAN, danger_level=3,
        searchable_spots=["bargain_bin", "back_shelf"],
        ascii_art=r"""
     _________________________
    | GENERAL STORE           |
    |  ___   ___   ___        |
    | |   | |   | |   |       |
    | |snk| |cmp| |clo|       |
    | |___| |___| |___|       |
    |                         |
    |    [COUNTER]            |
    |     shopkeeper          |
    |_________________________|
""")

    locations["restaurant"] = Location(
        location_id="restaurant", name="Pine Valley Restaurant",
        description="A cozy restaurant with checkered tablecloths and the aroma of amazing cooking. The kitchen is visible through a window. A 'NOW HIRING' sign is posted by the door.",
        connections={"east": "town_square"},
        requires_disguise=Disguise.HUMAN, danger_level=3,
        searchable_spots=["empty_table", "kitchen_window"],
        ascii_art=r"""
     _________________________
    |  PINE VALLEY RESTAURANT |
    |   ___    ___    ___     |
    |  |___|  |___|  |___|    |
    |  tables  tables tables  |
    |                         |
    |  [KITCHEN >>>]          |
    |   chef cooking...       |
    |  NOW HIRING!            |
    |_________________________|
""")

    locations["gas_station"] = Location(
        location_id="gas_station", name="Gas Station",
        description="A small gas station with a mini-mart attached. The attendant is watching a tiny TV. Snacks and drinks line the shelves. There's an old arcade machine in the corner.",
        connections={"north": "town_square"},
        requires_disguise=Disguise.HUMAN, danger_level=2,
        searchable_spots=["mini_mart_shelf", "arcade_machine", "dumpster"],
        ascii_art=r"""
     _________________________
    |  GAS STATION            |
    |   ___                   |
    |  | $ | PUMPS            |
    |  |___|                  |
    |   ___________           |
    |  | MINI MART |          |
    |  | snacks!   |          |
    |  |___________|          |
    |         [ARCADE]        |
    |_________________________|
""")

    locations["golf_course_entrance"] = Location(
        location_id="golf_course_entrance", name="Golf Course Entrance",
        description="The entrance to Pine Valley Golf Resort. Perfectly manicured green grass stretches as far as you can see. A guard checks passes at the gate.",
        connections={"east": "main_road", "south": "golf_course"},
        requires_disguise=Disguise.GOLF, danger_level=3,
        searchable_spots=["golf_cart", "pro_shop_window"],
        ascii_art=r"""
     _________________________
    | PINE VALLEY GOLF RESORT |
    |                         |
    |  [GUARD]  ===GATE===    |
    |                         |
    |  ~~~~  green  ~~~~      |
    |  ~~~~  grass  ~~~~      |
    |_________________________|
""")

    locations["golf_course"] = Location(
        location_id="golf_course", name="Golf Course",
        description="The beautiful 18-hole golf course. Rolling hills of perfect grass, sand traps, and a serene pond. This would be a great place to play... or to search for lost balls and abandoned snacks.",
        connections={"north": "golf_course_entrance", "east": "golf_clubhouse"},
        requires_disguise=Disguise.GOLF, danger_level=2,
        searchable_spots=["sand_trap", "pond_edge", "golf_cart_2", "snack_cart"],
        ascii_art=r"""
    ~~~ GOLF COURSE ~~~
     ___      o         ___
    / 1 \    /|    _   / 9 \
    \___/ FLAG |  ( )  \___/
              / \  |
    ~pond~         |___
    ~~~~~~    [snack cart]
""")

    locations["golf_clubhouse"] = Location(
        location_id="golf_clubhouse", name="Golf Clubhouse",
        description="The luxurious golf clubhouse. Leather chairs, a trophy case, and a bar serving fancy drinks. The club president sits in a big chair looking important.",
        connections={"west": "golf_course"},
        requires_disguise=Disguise.BUSINESS, danger_level=4,
        searchable_spots=["trophy_case", "bar_counter", "coat_room"],
        ascii_art=r"""
     _________________________
    |    GOLF CLUBHOUSE       |
    |                         |
    |  [TROPHY]  [BAR]       |
    |   CASE    drinks!      |
    |                         |
    |     PRESIDENT           |
    |    (important)          |
    |    [coat room]          |
    |_________________________|
""")

    locations["marina"] = Location(
        location_id="marina", name="Marina",
        description="A small marina with several boats bobbing in the water. A bait shop sells fishing supplies. An old fisherman sits on the dock, and a speedboat is locked up with a chain.",
        connections={"north": "fishing_lake", "east": "island"},
        searchable_spots=["bait_shop_exterior", "old_dock", "speedboat"],
        ascii_art=r"""
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ~                              ~
    ~  [BAIT SHOP]   __|____|__   ~
    ~                |  BOATS  |   ~
    ~   fisherman    |_________|   ~
    ~    ><>                       ~
    ~         SPEEDBOAT (locked)   ~
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
""")

    locations["island"] = Location(
        location_id="island", name="Mysterious Island",
        description="A small island in the middle of the lake. Ancient trees grow here, and there are signs of an old campsite. An 'X' is scratched into a large flat rock. Legend says treasure is buried here...",
        connections={"west": "marina"},
        searchable_spots=["x_marks_spot", "old_campsite", "hollow_tree"],
        ascii_art=r"""
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ~       ___________         ~
    ~      /  ISLAND   \        ~
    ~     / ^  ^  ^  ^  \       ~
    ~    |  |  X  |  |   |      ~
    ~    | treasure??     |      ~
    ~     \  old camp   /       ~
    ~      \___________/        ~
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
""")

    return locations


# ============================================================================
# NPCs & QUESTS
# ============================================================================

def build_npcs():
    npcs = {}

    npcs["ranger_rick"] = NPC(
        name="Ranger Rick", description="A friendly but observant park ranger with a big mustache.",
        location_id="ranger_station",
        dialogue={
            "default": ["Hey there! Welcome to Pine Valley National Park!", "We've had reports of a sasquatch in the area. Can you believe it?"],
            "quest": ["Say, you look like a capable person. I've got a problem...", "Some campers reported a BEAR near Campsite B!", "Could you check it out? I'll pay you $50 if you handle it!"],
            "quest_complete": ["You chased off the bear?! Incredible!", "Here's your $50 as promised. You're a real ranger at heart!"],
        },
        gives_quest="bear_patrol")

    npcs["old_fisherman"] = NPC(
        name="Old Pete", description="A weathered old fisherman who's been fishing this lake for 40 years.",
        location_id="marina",
        dialogue={
            "default": ["The fish ain't bitin' today, but they will tomorrow!", "Best spot for trout is over by the big rock, trust me."],
            "quest": ["Hey stranger, I've got a proposition for ya.", "I lost my lucky fishing lure somewhere near the Berry Bushes.", "If you find it, I'll give you my spare Fishing Rod!"],
            "quest_complete": ["My lucky lure! Oh, you've made an old man very happy!", "Here, take this fishing rod. It's served me well."],
        },
        gives_quest="lucky_lure", can_trade=True, inventory=["fish_raw", "fishing_rod"])

    npcs["campsite_mom"] = NPC(
        name="Karen", description="A frazzled mom trying to keep track of three energetic kids.",
        location_id="campsite_a",
        dialogue={
            "default": ["TOMMY! PUT THAT DOWN! Sorry, what were you saying?", "Oh! Help yourself to some fruit from our picnic table!"],
            "distracted": ["TOMMY! SARAH! COME BACK HERE!", "(The picnic table is completely unguarded...)"],
        })

    npcs["teenager"] = NPC(
        name="Jake", description="A bored teenager scrolling through his phone at the RV site.",
        location_id="campsite_b",
        dialogue={
            "default": ["*doesn't look up from phone* ...huh? Oh. Hey.", "This campground has NO signal. Zero bars. Kill me.", "Wait... are you wearing a COSTUME? That's kinda cool actually."],
        },
        can_trade=True, inventory=["energy_drink", "pizza_slice"])

    npcs["shopkeeper"] = NPC(
        name="Martha", description="The eagle-eyed shopkeeper of the General Store.",
        location_id="general_store",
        dialogue={
            "default": ["Welcome to the General Store! Everything you need, right here.", "Looking for camping supplies? We've got the best in town!"],
            "suspicious": ["I've got my eye on you, stranger.", "Hey! Keep your hands where I can see them!"],
        },
        can_trade=True, inventory=["apple", "sandwich", "flashlight", "binoculars", "map", "human_clothes", "shovel"])

    npcs["chef"] = NPC(
        name="Chef Bruno", description="A large, enthusiastic Italian chef with a booming voice.",
        location_id="restaurant",
        dialogue={
            "default": ["WELCOME! You hungry? OF COURSE you hungry! Everyone hungry!", "My restaurant is the BEST in Pine Valley! No argument!"],
            "quest": ["Mamma mia! I have a BIG problem!", "My supplier didn't deliver! I need FRESH ingredients!", "Bring me 3 Fish and 2 Mushrooms, and I'll make you the BEST meal!", "Plus I'll pay you AND give you my spare Chef Outfit!"],
            "quest_complete": ["MAGNIFICO! These ingredients are PERFECT!", "Here - a meal fit for a KING! And this chef outfit - you earned it!"],
        },
        gives_quest="chef_ingredients", can_trade=True, inventory=["steak", "burger", "fish_cooked"])

    npcs["golf_guard"] = NPC(
        name="Security Guard Stan", description="A stern security guard checking passes at the golf course.",
        location_id="golf_course_entrance",
        dialogue={"default": ["This is a PRIVATE golf course. Members and guests only.", "No pass, no entry. Those are the rules."]})

    npcs["club_president"] = NPC(
        name="President Worthington III", description="An impossibly wealthy man in a blazer, sipping brandy.",
        location_id="golf_clubhouse",
        dialogue={
            "default": ["Ah, another member of the club! Splendid!", "Care for a round? I warn you, my handicap is quite formidable!"],
            "quest": ["I say! I've lost my PRICELESS antique coin on the golf course!", "Find it and I'll reward you HANDSOMELY! $200 and a VIP Pass!"],
            "quest_complete": ["MY COIN! Oh, you wonderful, wonderful person!", "Here's $200 and a VIP Pass, as promised!"],
        },
        gives_quest="lost_coin")

    npcs["gas_station_attendant"] = NPC(
        name="Dave", description="A laid-back gas station attendant watching a tiny TV.",
        location_id="gas_station",
        dialogue={"default": ["*eyes glued to TV* ...yeah? Fill 'er up?", "Did you hear about the sasquatch sightings? Crazy stuff.", "I've got the high score on that arcade machine. Try to beat it!"]},
        can_trade=True, inventory=["energy_drink", "donut", "pizza_slice", "sandwich"])

    npcs["snack_bar_worker"] = NPC(
        name="Lisa", description="A college student working the campground snack bar for summer.",
        location_id="snack_bar",
        dialogue={
            "default": ["Welcome to the snack bar! What can I get you?", "The burgers are pretty good here, if I do say so myself."],
            "quest": ["Hey, between you and me, I could use some help.", "The ice machine broke and we're out of ice for the drinks.", "There's a bag of ice at the General Store. Can you grab it for me?", "I'll give you free burgers for a WEEK!"],
            "quest_complete": ["You got the ice! You're a lifesaver!", "Here, have a burger on the house. Actually, have TWO!"],
        },
        gives_quest="ice_run", can_trade=True, inventory=["burger", "energy_drink"])

    return npcs


def build_quests():
    quests = {}
    quests["bear_patrol"] = Quest("bear_patrol", "Bear Patrol", "Ranger Rick needs you to chase off a bear near Campsite B.",
        steps=["Talk to Ranger Rick at the Ranger Station", "Go to Campsite B and find the bear", "Chase off the bear (use the 'scare' action)", "Return to Ranger Rick for your reward"],
        reward_money=50, reward_items=["ranger_station_key"])
    quests["lucky_lure"] = Quest("lucky_lure", "The Lucky Lure", "Old Pete lost his lucky fishing lure near the Berry Bushes.",
        steps=["Talk to Old Pete at the Marina", "Search the Berry Bushes area for the lucky lure", "Return the lure to Old Pete"],
        reward_money=0, reward_items=["fishing_rod"])
    quests["chef_ingredients"] = Quest("chef_ingredients", "Fresh Ingredients", "Chef Bruno needs 3 Raw Fish and 2 Forest Mushrooms.",
        steps=["Talk to Chef Bruno at the Restaurant", "Catch 3 fish (need fishing rod + go to Fishing Lake)", "Find 2 mushrooms in the Deep Forest", "Bring ingredients to Chef Bruno"],
        reward_money=75, reward_items=["chef_outfit", "steak"], prerequisite="lucky_lure")
    quests["lost_coin"] = Quest("lost_coin", "The Lost Coin", "President Worthington III lost an antique coin on the golf course.",
        steps=["Talk to President Worthington at the Golf Clubhouse", "Search the Golf Course for the antique coin", "Return the coin to the President"],
        reward_money=200, reward_items=["vip_pass"])
    quests["ice_run"] = Quest("ice_run", "Ice Run", "Lisa at the Snack Bar needs a bag of ice from the General Store.",
        steps=["Talk to Lisa at the Snack Bar", "Go to the General Store and buy ice", "Bring the ice back to Lisa"],
        reward_money=0, reward_items=["burger", "burger"])
    quests["treasure_hunt"] = Quest("treasure_hunt", "The Hidden Treasure", "Find the legendary treasure hidden somewhere in the park!",
        steps=["Find the Treasure Map (hidden in the Deep Forest)", "Decipher the map clues", "Get a boat to reach the Mysterious Island", "Dig up the treasure on the island!"],
        reward_money=500, reward_items=["antique_coin"])
    quests["main_story"] = Quest("main_story", "The Great Feast",
        "Prepare the ULTIMATE feast! Collect the finest foods from across Pine Valley to throw the greatest Sasquatch dinner party ever!",
        steps=["Collect a Steak from the Restaurant", "Collect Honey from the Berry Bushes", "Catch a fish and cook it", "Find a Picnic Basket from the campground", "Collect berries and mushrooms from the forest", "Return everything to your cave for THE FEAST!"],
        reward_money=0, reward_items=[])
    return quests


# ============================================================================
# GAME ENGINE
# ============================================================================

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
        self.locations["berry_bushes"].items.extend(["berries", "berries"])
        self.locations["campsite_a"].items.extend(["apple", "sandwich"])
        self.locations["campsite_b"].items.append("pizza_slice")
        self.locations["snack_bar"].items.append("donut")
        self.locations["ranger_station"].items.append("donut")
        self.locations["deep_forest"].items.extend(["mushroom", "mushroom"])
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

    def current_location(self):
        return self.locations[self.player.current_location]

    def get_status(self):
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
            f"{'='*50}")

    def _make_bar(self, current, maximum):
        filled = int((current / maximum) * 20)
        empty = 20 - filled
        if current > 30:
            return f"[{'#' * filled}{'.' * empty}]"
        else:
            return f"[{'!' * filled}{'.' * empty}]"

    def look(self):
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
            item_names = [self.all_items[i].name for i in loc.items if i in self.all_items]
            if item_names:
                self.log(f"\n  You can see: {', '.join(item_names)}")
        if loc.connections:
            self.log("\n  Exits:")
            for direction, dest_id in loc.connections.items():
                self.log(f"    {direction.upper()}: {self.locations[dest_id].name}")
        npcs_here = [n for n in self.npcs.values() if n.location_id == loc.location_id]
        if npcs_here:
            self.log("\n  People here:")
            for npc in npcs_here:
                self.log(f"    - {npc.name}: {npc.description}")
        if loc.searchable_spots:
            self.log(f"\n  Searchable spots: {', '.join(s.replace('_', ' ') for s in loc.searchable_spots)}")
        if loc.danger_level > 0:
            danger_words = ["", "Low", "Moderate", "High", "Very High", "Extreme"]
            self.log(f"\n  Danger Level: {danger_words[min(loc.danger_level, 5)]}")

    def move(self, direction):
        loc = self.current_location()
        direction = direction.lower()
        aliases = {"n": "north", "s": "south", "e": "east", "w": "west", "u": "up", "d": "down"}
        direction = aliases.get(direction, direction)
        if direction not in loc.connections:
            self.log(f"  You can't go {direction} from here.")
            return False
        dest_id = loc.connections[direction]
        dest = self.locations[dest_id]
        if dest.requires_disguise and dest.requires_disguise != Disguise.NONE:
            if self.player.current_disguise == Disguise.NONE:
                self.log("  You can't go there looking like a SASQUATCH!")
                self.log(f"  You need a disguise: {dest.requires_disguise.value.replace('_', ' ').title()}")
                return False
            disguise_levels = {Disguise.NONE: 0, Disguise.HUMAN: 1, Disguise.GOLF: 2, Disguise.CHEF: 2, Disguise.RANGER: 3, Disguise.BUSINESS: 4}
            if disguise_levels.get(self.player.current_disguise, 0) < disguise_levels.get(dest.requires_disguise, 0):
                self.log("  Your current disguise isn't good enough for this area.")
                self.log(f"  You need: {dest.requires_disguise.value.replace('_', ' ').title()}")
                return False
        if dest_id == "island" and "boat_key" not in self.player.inventory:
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
        if random.randint(1, 100) <= detection_chance:
            self._get_spotted()

    def _get_spotted(self):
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
        loc = self.current_location()
        item_name = item_name.lower().replace(" ", "_")
        found_id = None
        for item_id in loc.items:
            if item_id == item_name or (item_id in self.all_items and self.all_items[item_id].name.lower().replace(" ", "_") == item_name):
                found_id = item_id
                break
        if not found_id:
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
        self.log("  *MUNCH MUNCH MUNCH*")
        self.log(f"  You devour the {item.name}! (+{gained} hunger)")
        if item.hunger_restore >= 40:
            self.log("  That was DELICIOUS! You feel fully energized!")
        elif item.hunger_restore >= 20:
            self.log("  Mmm, tasty! That hit the spot.")
        else:
            self.log("  A small snack, but every bit helps!")
        return True

    def equip(self, item_name):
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
        if self.player.current_disguise == Disguise.NONE:
            self.log("  You're already in full sasquatch mode!")
            return False
        self.log(f"  You rip off the {self.player.equipped_disguise_item.name}!")
        self.log("  Ahh, much more comfortable as a natural sasquatch.")
        self.player.equipped_disguise_item = None
        self.player.current_disguise = Disguise.NONE
        self.player.stealth = 50
        return True

    def show_inventory(self):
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
            self.log(f"    {name}{count_str} [{item.item_type.value}] - {item.description}")
        self.log(f"\n  Total items: {len(self.player.inventory)}")

    def search(self, spot_name=None):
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
            return guaranteed.pop(key)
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
        if npc.gives_quest and npc.gives_quest in self.quests:
            quest = self.quests[npc.gives_quest]
            if quest.completed and "quest_complete" in npc.dialogue:
                self.log(f'  {npc.name}: "{random.choice(npc.dialogue["quest_complete"])}"')
                return
            elif npc.gives_quest not in self.player.quests_active and npc.gives_quest not in self.player.quests_completed:
                if "quest" in npc.dialogue:
                    for line in npc.dialogue["quest"]:
                        self.log(f'  {npc.name}: "{line}"')
                    self._accept_quest(npc.gives_quest)
                    return
        if "default" in npc.dialogue:
            self.log(f'  {npc.name}: "{random.choice(npc.dialogue["default"])}"')

    def _accept_quest(self, quest_id):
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
        if "fishing_rod" not in self.player.inventory:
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
        if random.randint(1, 100) <= catch_chance:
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

    def cook(self):
        loc = self.current_location()
        if loc.location_id not in ("sasquatch_cave", "campsite_a", "campsite_b"):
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
        loc = self.current_location()
        npcs_here = [n for n in self.npcs.values() if n.location_id == loc.location_id and n.can_trade]
        if not npcs_here:
            self.log("  There's nobody here to buy from.")
            return
        npc = npcs_here[0]
        item_name = item_name.lower().replace(" ", "_")
        found_id = None
        for item_id in npc.inventory:
            if item_id == item_name or (item_id in self.all_items and item_name in item_id):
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
        loc = self.current_location()
        npcs_here = [n for n in self.npcs.values() if n.location_id == loc.location_id and n.can_trade]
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
            if random.random() < 0.5:
                dropped = random.choice(["sandwich", "apple", "energy_drink", "pizza_slice"])
                loc.items.append(dropped)
                self.log(f"  Someone dropped a {self.all_items[dropped].name} while fleeing!")
        else:
            self.log("  ...nothing happens. Maybe save that for when you really need it.")

    def sleep(self):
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
                self.log(f"    [DONE] {self.quests[qid].name}")

    def skills_status(self):
        self.log("\n  === SKILLS ===")
        for skill, level in self.player.skills.items():
            bar = "#" * level + "." * (10 - level)
            self.log(f"    {skill.title():12s} [{bar}] {level}/10")

    def stats(self):
        self.log("\n  === SASQUATCH STATS ===")
        self.log(f"  Days survived: {self.player.day}")
        self.log(f"  Times spotted: {self.player.times_caught}")
        self.log(f"  Items stolen: {self.player.items_stolen}")
        self.log(f"  Fish caught: {self.player.fish_caught}")
        self.log(f"  Money earned: ${self.player.money}")
        self.log(f"  Locations discovered: {len(self.player.discovered_locations)}/{len(self.locations)}")
        self.log(f"  Quests completed: {len(self.player.quests_completed)}/{len(self.quests)}")

    def map_view(self):
        self.log("\n  === PINE VALLEY MAP ===")
        if "map" not in self.player.inventory:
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
        if "bear_patrol" in self.player.quests_active and self.bear_chased:
            if self.player.current_location == "ranger_station":
                self.complete_quest("bear_patrol")
                self.log("  Ranger Rick: 'You're my hero! Here's your reward!'")
        if "lucky_lure" in self.player.quests_active:
            if self.player.current_location == "marina":
                self.complete_quest("lucky_lure")
                self.log("  Old Pete: 'My lucky lure! Well, here's that fishing rod!'")
        if "chef_ingredients" in self.player.quests_active:
            fish_count = self.player.inventory.count("fish_raw")
            mush_count = self.player.inventory.count("mushroom")
            if fish_count >= 3 and mush_count >= 2 and self.player.current_location == "restaurant":
                for _ in range(3):
                    self.player.inventory.remove("fish_raw")
                for _ in range(2):
                    self.player.inventory.remove("mushroom")
                self.complete_quest("chef_ingredients")
        if "lost_coin" in self.player.quests_active:
            if "antique_coin" in self.player.inventory and self.player.current_location == "golf_clubhouse":
                self.player.inventory.remove("antique_coin")
                self.complete_quest("lost_coin")
        if "main_story" in self.player.quests_active:
            if self.player.current_location == "sasquatch_cave":
                needed = ["steak", "honey", "fish_cooked", "picnic_basket", "berries", "mushroom"]
                if all(item in self.player.inventory for item in needed):
                    for item in needed:
                        self.player.inventory.remove(item)
                    self.complete_quest("main_story")
                    self.game_won = True
                    self._show_victory()

    def _show_victory(self):
        self.log("""
  =====================================================
  =                                                   =
  =          YOU DID IT! THE GREAT FEAST!              =
  =                                                   =
  =      You've prepared the ultimate Sasquatch        =
  =      dinner party! The finest foods from all       =
  =      across Pine Valley are spread out on a        =
  =      big flat rock in your cave.                   =
  =                                                   =
  =      You sit down, crack your knuckles,            =
  =      and dig in...                                 =
  =                                                   =
  =      *MUNCH MUNCH MUNCH MUNCH MUNCH*               =
  =                                                   =
  =      It's the best meal you've ever had.           =
  =      Life is good when you're a Sneaky Sasquatch.  =
  =                                                   =
  =              ~ THE END ~                           =
  =                                                   =
  =      (But feel free to keep exploring!)            =
  =                                                   =
  =====================================================
""")
        self.stats()

    def play_golf(self):
        loc = self.current_location()
        if loc.location_id != "golf_course":
            self.log("  You can't play golf here! Head to the Golf Course.")
            return
        if "golf_club" not in self.player.inventory:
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
            score_name = {-2: "EAGLE!", -1: "Birdie!", 0: "Par", 1: "Bogey", 2: "Double Bogey"}.get(score, "...yikes")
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
        loc = self.current_location()
        if loc.location_id != "gas_station":
            self.log("  There's no arcade machine here.")
            return
        if self.player.money < 1:
            self.log("  The arcade costs $1 to play. You're broke!")
            return
        self.player.money -= 1
        self.log("\n  === SASQUATCH SMASH - ARCADE GAME ===")
        self.log("  Guide Sasquatch through the obstacle course!\n")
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
            self.player.money += 10
            self.log("  Prize: $10!")
        elif score >= 500:
            self.log("  Not bad! Dave nods approvingly.")
        else:
            self.log("  Dave: 'Better luck next time, buddy.'")

    def race(self):
        loc = self.current_location()
        if loc.location_id not in ("forest_path", "main_road"):
            self.log("  You can't race here. Try the Forest Path or Main Road!")
            return
        self.log("\n  === SASQUATCH SPRINT ===")
        self.log("  A challenger appears! Race to the finish!\n")
        player_speed = random.randint(50, 100) + self.player.skills["sneaking"] * 3
        opponent_speed = random.randint(60, 95)
        for meter in range(0, 101, 20):
            p_pos = min(100, int(meter * player_speed / 100))
            o_pos = min(100, int(meter * opponent_speed / 100))
            self.log(f"  You: [S{'=' * (p_pos // 5)}>{' ' * (20 - p_pos // 5)}]")
            self.log(f"  NPC: [R{'=' * (o_pos // 5)}>{' ' * (20 - o_pos // 5)}]")
            self.log("")
        if player_speed > opponent_speed:
            self.log("  YOU WIN! *victory roar*")
            prize = random.randint(10, 30)
            self.player.money += prize
            self.player.races_won += 1
            self.log(f"  Prize: ${prize}!")
        else:
            self.log("  You lost! The opponent crosses the finish line first.")
        self.player.hunger -= 8
        self._advance_time()

    def _find_inventory_item(self, name):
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
        order = [TimeOfDay.DAWN, TimeOfDay.MORNING, TimeOfDay.AFTERNOON, TimeOfDay.EVENING, TimeOfDay.NIGHT]
        idx = order.index(self.player.time_of_day)
        if idx < len(order) - 1:
            self.player.time_of_day = order[idx + 1]
        else:
            self.log("  It's getting very late... you should head back to your cave to sleep.")

    def _check_hunger(self):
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
        if random.randint(1, 100) <= 5:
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
        save_data = {
            "player": {
                "hunger": self.player.hunger, "money": self.player.money,
                "stealth": self.player.stealth, "reputation": self.player.reputation,
                "current_location": self.player.current_location,
                "current_disguise": self.player.current_disguise.value,
                "inventory": self.player.inventory,
                "quests_active": self.player.quests_active,
                "quests_completed": self.player.quests_completed,
                "skills": self.player.skills, "day": self.player.day,
                "time_of_day": self.player.time_of_day.value,
                "times_caught": self.player.times_caught,
                "items_stolen": self.player.items_stolen,
                "fish_caught": self.player.fish_caught,
                "discovered_locations": self.player.discovered_locations,
            },
            "world": {"bear_chased": self.bear_chased, "game_won": self.game_won, "weather": self.weather.value},
        }
        with open(filename, "w") as f:
            json.dump(save_data, f, indent=2)
        self.log(f"  Game saved to {filename}!")

    def load_game(self, filename="savegame.json"):
        if not os.path.exists(filename):
            self.log("  No save file found!")
            return False
        with open(filename) as f:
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


# ============================================================================
# MAIN GAME LOOP
# ============================================================================

TITLE_ART = r"""
================================================================
=                                                              =
=           SNEAKY SASQUATCH ADVENTURE                         =
=           ~~~~~~~~~~~~~~~~~~~~~~~~~~                         =
=                                                              =
=                    __------__                                 =
=                   /  o    o  \                                =
=                  |    ____    |                               =
=                  |   /    \   |                               =
=                   \  \__/   /                                 =
=               /\   \______/   /\                              =
=              /  \  |      |  /  \                             =
=             / /\ \ |  ()  | / /\ \                            =
=            / /  \ \|      |/ /  \ \                           =
=           /_/    \_\      /_/    \_\                          =
=                  | |      | |                                =
=                  |_|      |_|                                =
=                  / \      / \                                =
=                 /   \    /   \                                =
=                                                              =
=     You are a Sasquatch living in the mountains near         =
=     Pine Valley National Park. Your mission: sneak around,   =
=     steal food, wear disguises, complete quests, and         =
=     prepare the ULTIMATE FEAST!                              =
=                                                              =
=     Type 'help' for commands.                                =
=                                                              =
================================================================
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
    sleep           - Sleep in your cave (advance day)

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

    if os.path.exists("savegame.json"):
        answer = input("  Save file found! Load game? (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            engine.load_game()
        else:
            print("  Starting new game!")
            engine.look()
    else:
        engine.look()

    for msg in engine.get_messages():
        print(msg)
    print(engine.get_status())

    while engine.running:
        try:
            raw = input("\n  > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Thanks for playing Sneaky Sasquatch Adventure!")
            break

        if not raw:
            continue

        parts = raw.lower().split(maxsplit=1)
        command = parts[0]
        args = parts[1] if len(parts) > 1 else ""

        aliases = {"n": "north", "s": "south", "e": "east", "w": "west",
                   "i": "inventory", "h": "help", "q": "quests", "l": "look", "inv": "inventory"}
        command = aliases.get(command, command)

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
            engine.show_inventory()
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
            pass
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
            continue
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

        engine.check_quest_completion()
        for msg in engine.get_messages():
            print(msg)
        print(engine.get_status())

    return 0


if __name__ == "__main__":
    sys.exit(main())
