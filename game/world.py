"""World map and location definitions."""

from game.models import Location, Disguise


def build_world():
    """Build and return all game locations as a dictionary."""
    locations = {}

    # === FOREST / WILDERNESS AREA ===

    locations["sasquatch_cave"] = Location(
        location_id="sasquatch_cave",
        name="Sasquatch's Cave",
        description=(
            "Your cozy cave home nestled in the mountainside. Moss covers the entrance, "
            "and inside you've got a comfy pile of leaves for a bed, some shiny rocks "
            "you've collected, and your trusty food stash (currently empty). "
            "The morning sun filters through the trees outside."
        ),
        connections={
            "south": "forest_path",
        },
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
""",
    )

    locations["forest_path"] = Location(
        location_id="forest_path",
        name="Forest Path",
        description=(
            "A winding dirt path through tall pine trees. Squirrels chatter above, "
            "and you can hear a stream nearby. The scent of pine needles fills the air. "
            "Bushes along the path rustle with hidden wildlife."
        ),
        connections={
            "north": "sasquatch_cave",
            "south": "campground_entrance",
            "east": "berry_bushes",
            "west": "deep_forest",
        },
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
""",
    )

    locations["berry_bushes"] = Location(
        location_id="berry_bushes",
        name="Berry Bushes",
        description=(
            "A clearing with wild berry bushes everywhere! Blueberries, "
            "blackberries, and some you probably shouldn't eat. "
            "Bees buzz lazily around a large hive hanging from a nearby tree."
        ),
        connections={
            "west": "forest_path",
            "south": "fishing_lake",
        },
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
""",
    )

    locations["deep_forest"] = Location(
        location_id="deep_forest",
        name="Deep Forest",
        description=(
            "The trees grow thick and ancient here. Shafts of light barely "
            "penetrate the canopy. Strange mushrooms grow at the base of enormous oaks. "
            "You hear something rustling deeper in the woods... could be treasure, "
            "could be trouble."
        ),
        connections={
            "east": "forest_path",
            "north": "hidden_grove",
        },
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
""",
    )

    locations["hidden_grove"] = Location(
        location_id="hidden_grove",
        name="Hidden Grove",
        description=(
            "A magical hidden grove! Fireflies dance even during the day, "
            "and there's an old stone pedestal in the center with strange markings. "
            "This place feels ancient and special. Perfect hiding spot."
        ),
        connections={
            "south": "deep_forest",
        },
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
""",
    )

    locations["fishing_lake"] = Location(
        location_id="fishing_lake",
        name="Fishing Lake",
        description=(
            "A beautiful mountain lake with crystal clear water. Fish leap "
            "occasionally, creating ripples across the surface. There's a "
            "rickety wooden dock and a couple of boats tied up. "
            "A perfect spot for fishing... if you have a rod."
        ),
        connections={
            "north": "berry_bushes",
            "west": "campground_entrance",
            "south": "marina",
        },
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
""",
    )

    # === CAMPGROUND AREA ===

    locations["campground_entrance"] = Location(
        location_id="campground_entrance",
        name="Campground Entrance",
        description=(
            "The entrance to Pine Valley Campground. A big wooden sign reads "
            "'WELCOME CAMPERS!' A ranger booth sits at the entrance, and beyond "
            "it you can see tents, RVs, and the smell of campfire cooking. "
            "Your stomach growls..."
        ),
        connections={
            "north": "forest_path",
            "east": "fishing_lake",
            "south": "campsite_a",
            "west": "parking_lot",
        },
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
""",
    )

    locations["campsite_a"] = Location(
        location_id="campsite_a",
        name="Campsite A - Family Area",
        description=(
            "A busy family campsite! Kids run around, someone's grilling burgers, "
            "and coolers sit unattended by several tents. A family is distracted "
            "playing frisbee. Their picnic table is loaded with food..."
        ),
        connections={
            "north": "campground_entrance",
            "east": "campsite_b",
            "south": "snack_bar",
        },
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
""",
    )

    locations["campsite_b"] = Location(
        location_id="campsite_b",
        name="Campsite B - RV Area",
        description=(
            "The RV section of the campground. Big recreational vehicles are parked "
            "in neat rows. Some have awnings out with tables underneath. "
            "An elderly couple naps in lawn chairs while their grill smokes away. "
            "A teenager is glued to their phone, oblivious to everything."
        ),
        connections={
            "west": "campsite_a",
            "south": "ranger_station",
        },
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
""",
    )

    locations["snack_bar"] = Location(
        location_id="snack_bar",
        name="Campground Snack Bar",
        description=(
            "A small snack bar with a window counter. The menu shows burgers, "
            "hot dogs, ice cream, and drinks. A bored teenager works the counter. "
            "There's a 'HELP WANTED' sign in the window."
        ),
        connections={
            "north": "campsite_a",
            "east": "ranger_station",
        },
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
""",
    )

    locations["ranger_station"] = Location(
        location_id="ranger_station",
        name="Ranger Station",
        description=(
            "The official Park Ranger station. Maps, wildlife posters, and "
            "emergency equipment line the walls. A box of donuts sits on the desk. "
            "Rangers come and go throughout the day. "
            "There's a back room that looks interesting..."
        ),
        connections={
            "west": "snack_bar",
            "north": "campsite_b",
            "south": "main_road",
        },
        requires_disguise=Disguise.RANGER,
        danger_level=4,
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
""",
    )

    # === TOWN AREA ===

    locations["parking_lot"] = Location(
        location_id="parking_lot",
        name="Parking Lot",
        description=(
            "A dusty gravel parking lot at the edge of the campground. "
            "Various cars and trucks are parked here. Someone left their "
            "car window cracked open... A road leads south toward town."
        ),
        connections={
            "east": "campground_entrance",
            "south": "main_road",
        },
        danger_level=2,
        searchable_spots=["open_car_window", "truck_bed", "parking_meter"],
        ascii_art=r"""
     ___   ___   ___   ___
    |CAR| |SUV| |VAN| |CAR|
    |___| |___| |___| |___|

    |CAR| |___| |TRK| |CAR|
    |___| empty  |___| |___|

    ======= EXIT ROAD =======
""",
    )

    locations["main_road"] = Location(
        location_id="main_road",
        name="Main Road",
        description=(
            "The main road connecting the campground to the nearby town. "
            "Cars zoom by occasionally. A bus stop sits on one side, and "
            "you can see the town buildings to the south. "
            "A sign points east to the Ranger Station and west to the Golf Course."
        ),
        connections={
            "north": "parking_lot",
            "south": "town_square",
            "east": "ranger_station",
            "west": "golf_course_entrance",
        },
        danger_level=3,
        searchable_spots=["bus_stop_bench", "roadside_ditch"],
        ascii_art=r"""
    ==============================
    ------- MAIN  ROAD -----------
    ==============================

    [BUS STOP]        --> TOWN

    <-- GOLF     RANGER -->
    ==============================
""",
    )

    locations["town_square"] = Location(
        location_id="town_square",
        name="Town Square",
        description=(
            "The charming town square of Pine Valley. A fountain bubbles in the center. "
            "There's a general store, a restaurant, and a gas station. "
            "Townspeople go about their day. You'll definitely need a disguise here!"
        ),
        connections={
            "north": "main_road",
            "east": "general_store",
            "west": "restaurant",
            "south": "gas_station",
        },
        requires_disguise=Disguise.HUMAN,
        danger_level=4,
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
""",
    )

    locations["general_store"] = Location(
        location_id="general_store",
        name="General Store",
        description=(
            "A quaint general store packed with supplies. Shelves of canned goods, "
            "camping equipment, snacks, and even some clothes. "
            "The shopkeeper eyes every customer carefully. "
            "A sign reads: 'SHOPLIFTERS WILL BE PROSECUTED.'"
        ),
        connections={
            "west": "town_square",
        },
        requires_disguise=Disguise.HUMAN,
        danger_level=3,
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
""",
    )

    locations["restaurant"] = Location(
        location_id="restaurant",
        name="Pine Valley Restaurant",
        description=(
            "A cozy restaurant with checkered tablecloths and the aroma of "
            "amazing cooking. The kitchen is visible through a window. "
            "A 'NOW HIRING' sign is posted by the door. "
            "The food here looks incredible..."
        ),
        connections={
            "east": "town_square",
        },
        requires_disguise=Disguise.HUMAN,
        danger_level=3,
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
    |                         |
    |  NOW HIRING!            |
    |_________________________|
""",
    )

    locations["gas_station"] = Location(
        location_id="gas_station",
        name="Gas Station",
        description=(
            "A small gas station with a mini-mart attached. "
            "The attendant is watching a tiny TV behind the counter. "
            "Snacks and drinks line the shelves. "
            "There's an old arcade machine in the corner."
        ),
        connections={
            "north": "town_square",
        },
        requires_disguise=Disguise.HUMAN,
        danger_level=2,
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
""",
    )

    # === GOLF COURSE ===

    locations["golf_course_entrance"] = Location(
        location_id="golf_course_entrance",
        name="Golf Course Entrance",
        description=(
            "The entrance to Pine Valley Golf Resort. Perfectly manicured "
            "green grass stretches as far as you can see. Rich-looking people "
            "in golf carts zoom by. A guard checks passes at the gate."
        ),
        connections={
            "east": "main_road",
            "south": "golf_course",
        },
        requires_disguise=Disguise.GOLF,
        danger_level=3,
        searchable_spots=["golf_cart", "pro_shop_window"],
        ascii_art=r"""
     _________________________
    | PINE VALLEY GOLF RESORT |
    |                         |
    |  [GUARD]  ===GATE===    |
    |                         |
    |  ~~~~  green  ~~~~      |
    |  ~~~~  grass  ~~~~      |
    |  ~~~~  everywhere ~~~~  |
    |_________________________|
""",
    )

    locations["golf_course"] = Location(
        location_id="golf_course",
        name="Golf Course",
        description=(
            "The beautiful 18-hole golf course. Rolling hills of perfect grass, "
            "sand traps, and a serene pond. Golfers concentrate on their swings. "
            "This would be a great place to play... or to search for lost balls "
            "and abandoned snacks."
        ),
        connections={
            "north": "golf_course_entrance",
            "east": "golf_clubhouse",
        },
        requires_disguise=Disguise.GOLF,
        danger_level=2,
        searchable_spots=["sand_trap", "pond_edge", "golf_cart_2", "snack_cart"],
        ascii_art=r"""
    ~~~ GOLF COURSE ~~~
     ___      o         ___
    / 1 \    /|    _   / 9 \
    \___/ FLAG |  ( )  \___/
              / \  |
    ~pond~         |___
    ~~~~~~    [snack cart]
""",
    )

    locations["golf_clubhouse"] = Location(
        location_id="golf_clubhouse",
        name="Golf Clubhouse",
        description=(
            "The luxurious golf clubhouse. Leather chairs, a trophy case, "
            "and a bar serving fancy drinks. The club president sits in a "
            "big chair looking important. This is where the VIPs hang out."
        ),
        connections={
            "west": "golf_course",
        },
        requires_disguise=Disguise.BUSINESS,
        danger_level=4,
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
""",
    )

    # === MARINA / WATER ===

    locations["marina"] = Location(
        location_id="marina",
        name="Marina",
        description=(
            "A small marina with several boats bobbing in the water. "
            "A bait shop sells fishing supplies. An old fisherman sits "
            "on the dock, and a speedboat is locked up with a chain."
        ),
        connections={
            "north": "fishing_lake",
            "east": "island",
        },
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
""",
    )

    locations["island"] = Location(
        location_id="island",
        name="Mysterious Island",
        description=(
            "A small island in the middle of the lake. Ancient trees grow here, "
            "and there are signs of an old campsite. An 'X' is scratched into "
            "a large flat rock. Legend says treasure is buried here..."
        ),
        connections={
            "west": "marina",
        },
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
""",
    )

    return locations
