"""Item definitions for the game."""

from game.models import Item, ItemType, Disguise


def get_all_items():
    """Return a dictionary of all items in the game."""
    return {
        # === FOOD ITEMS ===
        "apple": Item(
            name="Apple",
            item_type=ItemType.FOOD,
            description="A crispy red apple. Smells delicious!",
            value=2,
            hunger_restore=10,
        ),
        "sandwich": Item(
            name="Sandwich",
            item_type=ItemType.FOOD,
            description="A camper's turkey sandwich. Still fresh!",
            value=5,
            hunger_restore=25,
        ),
        "pizza_slice": Item(
            name="Pizza Slice",
            item_type=ItemType.FOOD,
            description="A cheesy slice of pepperoni pizza.",
            value=4,
            hunger_restore=20,
        ),
        "donut": Item(
            name="Donut",
            item_type=ItemType.FOOD,
            description="A glazed donut from the ranger station.",
            value=3,
            hunger_restore=15,
        ),
        "fish_raw": Item(
            name="Raw Fish",
            item_type=ItemType.FOOD,
            description="A freshly caught trout. Could be cooked...",
            value=8,
            hunger_restore=15,
        ),
        "fish_cooked": Item(
            name="Grilled Fish",
            item_type=ItemType.FOOD,
            description="Perfectly grilled trout. Smells amazing!",
            value=15,
            hunger_restore=40,
        ),
        "berries": Item(
            name="Wild Berries",
            item_type=ItemType.FOOD,
            description="A handful of wild blueberries from the forest.",
            value=1,
            hunger_restore=8,
        ),
        "burger": Item(
            name="Burger",
            item_type=ItemType.FOOD,
            description="A big juicy cheeseburger from the snack bar.",
            value=8,
            hunger_restore=35,
        ),
        "energy_drink": Item(
            name="Energy Drink",
            item_type=ItemType.FOOD,
            description="A can of SASQ Energy. Boosts your stealth temporarily!",
            value=5,
            hunger_restore=5,
        ),
        "picnic_basket": Item(
            name="Picnic Basket",
            item_type=ItemType.FOOD,
            description="A whole picnic basket! The motherlode!",
            value=20,
            hunger_restore=60,
        ),
        "mushroom": Item(
            name="Forest Mushroom",
            item_type=ItemType.FOOD,
            description="A tasty-looking mushroom from the deep forest.",
            value=3,
            hunger_restore=12,
        ),
        "honey": Item(
            name="Honey",
            item_type=ItemType.FOOD,
            description="Golden honey from a bee hive. Worth the stings!",
            value=10,
            hunger_restore=30,
        ),
        "steak": Item(
            name="Steak",
            item_type=ItemType.FOOD,
            description="A premium cut from the restaurant. Sizzling!",
            value=25,
            hunger_restore=50,
        ),

        # === DISGUISE ITEMS ===
        "human_clothes": Item(
            name="Human Clothes",
            item_type=ItemType.DISGUISE,
            description="A flannel shirt, jeans, and a big hat. Classic human look.",
            value=25,
            stealth_bonus=20,
            disguise=Disguise.HUMAN,
        ),
        "ranger_uniform": Item(
            name="Ranger Uniform",
            item_type=ItemType.DISGUISE,
            description="An official park ranger uniform. Opens many doors.",
            value=50,
            stealth_bonus=35,
            disguise=Disguise.RANGER,
        ),
        "business_suit": Item(
            name="Business Suit",
            item_type=ItemType.DISGUISE,
            description="A fancy suit and tie. Look like a real professional!",
            value=75,
            stealth_bonus=30,
            disguise=Disguise.BUSINESS,
        ),
        "golf_outfit": Item(
            name="Golf Outfit",
            item_type=ItemType.DISGUISE,
            description="Plaid pants and a polo. Fore!",
            value=40,
            stealth_bonus=25,
            disguise=Disguise.GOLF,
        ),
        "chef_outfit": Item(
            name="Chef Outfit",
            item_type=ItemType.DISGUISE,
            description="A chef's hat and apron. Access to kitchens!",
            value=35,
            stealth_bonus=25,
            disguise=Disguise.CHEF,
        ),

        # === TOOLS ===
        "fishing_rod": Item(
            name="Fishing Rod",
            item_type=ItemType.TOOL,
            description="A sturdy fishing rod. Time to catch some dinner!",
            value=30,
            stackable=False,
        ),
        "map": Item(
            name="Park Map",
            item_type=ItemType.TOOL,
            description="A detailed map of the national park and surrounding areas.",
            value=5,
            stackable=False,
        ),
        "flashlight": Item(
            name="Flashlight",
            item_type=ItemType.TOOL,
            description="A bright flashlight. Essential for nighttime sneaking.",
            value=15,
            stackable=False,
        ),
        "binoculars": Item(
            name="Binoculars",
            item_type=ItemType.TOOL,
            description="See things from far away. Great for scouting!",
            value=20,
            stackable=False,
        ),
        "shovel": Item(
            name="Shovel",
            item_type=ItemType.TOOL,
            description="A sturdy shovel. Dig up buried treasures!",
            value=15,
            stackable=False,
        ),
        "golf_club": Item(
            name="Golf Club",
            item_type=ItemType.TOOL,
            description="A shiny 9-iron. For the golf course, obviously.",
            value=40,
            stackable=False,
        ),

        # === KEY ITEMS ===
        "ranger_station_key": Item(
            name="Ranger Station Key",
            item_type=ItemType.KEY_ITEM,
            description="A key to the ranger station's back door.",
            value=0,
            stackable=False,
        ),
        "boat_key": Item(
            name="Boat Key",
            item_type=ItemType.KEY_ITEM,
            description="A key to the motorboat at the marina.",
            value=0,
            stackable=False,
        ),
        "vip_pass": Item(
            name="VIP Pass",
            item_type=ItemType.KEY_ITEM,
            description="An all-access VIP pass to the golf resort.",
            value=0,
            stackable=False,
        ),
        "treasure_map": Item(
            name="Treasure Map",
            item_type=ItemType.KEY_ITEM,
            description="An old, weathered map with an X marking a spot deep in the forest.",
            value=0,
            stackable=False,
        ),

        # === JUNK / SELLABLE ===
        "pinecone": Item(
            name="Pinecone",
            item_type=ItemType.JUNK,
            description="A big pinecone. Could sell it to a craft store?",
            value=1,
        ),
        "shiny_rock": Item(
            name="Shiny Rock",
            item_type=ItemType.JUNK,
            description="An unusually shiny rock. Ooh, sparkly!",
            value=5,
        ),
        "lost_wallet": Item(
            name="Lost Wallet",
            item_type=ItemType.JUNK,
            description="Someone dropped their wallet. There's cash inside!",
            value=25,
        ),
        "antique_coin": Item(
            name="Antique Coin",
            item_type=ItemType.JUNK,
            description="A very old coin. A collector might pay good money for this.",
            value=50,
        ),
    }
