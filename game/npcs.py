"""NPC definitions and quest system."""

from game.models import NPC, Quest


def build_npcs():
    """Return all NPCs in the game."""
    npcs = {}

    npcs["ranger_rick"] = NPC(
        name="Ranger Rick",
        description="A friendly but observant park ranger with a big mustache.",
        location_id="ranger_station",
        dialogue={
            "default": [
                "Hey there! Welcome to Pine Valley National Park!",
                "Make sure you follow the park rules - no feeding wildlife!",
                "We've had reports of a sasquatch in the area. Can you believe it?",
            ],
            "quest": [
                "Say, you look like a capable person. I've got a problem...",
                "Some campers reported a BEAR near Campsite B!",
                "Could you check it out? I'd go myself but I've got... paperwork.",
                "I'll pay you $50 if you handle it!",
            ],
            "quest_complete": [
                "You chased off the bear?! Incredible!",
                "Here's your $50 as promised. You're a real ranger at heart!",
            ],
            "suspicious": [
                "Hmm... you look a little... hairy for a ranger.",
                "Wait a minute... is that FUR under your uniform?!",
            ],
        },
        gives_quest="bear_patrol",
        can_trade=False,
    )

    npcs["old_fisherman"] = NPC(
        name="Old Pete",
        description="A weathered old fisherman who's been fishing this lake for 40 years.",
        location_id="marina",
        dialogue={
            "default": [
                "The fish ain't bitin' today, but they will tomorrow!",
                "Best spot for trout is over by the big rock, trust me.",
                "You know, I once caught a fish THIS big... well, maybe a bit smaller.",
            ],
            "quest": [
                "Hey stranger, I've got a proposition for ya.",
                "I lost my lucky fishing lure somewhere near the Berry Bushes.",
                "If you find it, I'll give you my spare Fishing Rod!",
                "That lure's been in my family for generations!",
            ],
            "quest_complete": [
                "My lucky lure! Oh, you've made an old man very happy!",
                "Here, take this fishing rod. It's served me well.",
                "Now go catch some dinner! The fish are always biting for lucky folk!",
            ],
            "has_rod": [
                "How's the fishing going? Remember - patience is key!",
                "Try the deep part of the lake for the big ones!",
            ],
        },
        gives_quest="lucky_lure",
        can_trade=True,
        inventory=["fish_raw", "fishing_rod"],
    )

    npcs["campsite_mom"] = NPC(
        name="Karen",
        description="A frazzled mom trying to keep track of three energetic kids.",
        location_id="campsite_a",
        dialogue={
            "default": [
                "TOMMY! PUT THAT DOWN! Sorry, what were you saying?",
                "Kids, stay away from the woods! There could be BEARS!",
                "Has anyone seen my cooler? I swear I left it right here...",
                "Oh! Help yourself to some fruit from our picnic table!",
            ],
            "distracted": [
                "TOMMY! SARAH! COME BACK HERE!",
                "*runs off chasing kids*",
                "(The picnic table is completely unguarded...)",
            ],
        },
        can_trade=False,
    )

    npcs["teenager"] = NPC(
        name="Jake",
        description="A bored teenager scrolling through his phone at the RV site.",
        location_id="campsite_b",
        dialogue={
            "default": [
                "*doesn't look up from phone* ...huh? Oh. Hey.",
                "This campground has NO signal. Zero bars. Kill me.",
                "My parents dragged me here. 'Family bonding.' Whatever.",
                "Wait... are you wearing a COSTUME? That's kinda cool actually.",
            ],
            "trade": [
                "You want my backpack? Ugh, fine. There's just snacks in it.",
                "I'll trade you whatever's in there for $10. I need vending machine money.",
            ],
        },
        can_trade=True,
        inventory=["energy_drink", "pizza_slice"],
    )

    npcs["shopkeeper"] = NPC(
        name="Martha",
        description="The eagle-eyed shopkeeper of the General Store.",
        location_id="general_store",
        dialogue={
            "default": [
                "Welcome to the General Store! Everything you need, right here.",
                "Looking for camping supplies? We've got the best in town!",
                "That'll be... hmm, are you paying cash?",
            ],
            "suspicious": [
                "I've got my eye on you, stranger.",
                "You break it, you buy it!",
                "Hey! Keep your hands where I can see them!",
            ],
            "friendly": [
                "Oh, you're becoming a regular! Nice to see you again.",
                "I've got some new stock in the back, want to take a look?",
            ],
        },
        can_trade=True,
        inventory=[
            "apple", "sandwich", "flashlight", "binoculars",
            "map", "human_clothes", "shovel",
        ],
    )

    npcs["chef"] = NPC(
        name="Chef Bruno",
        description="A large, enthusiastic Italian chef with a booming voice.",
        location_id="restaurant",
        dialogue={
            "default": [
                "WELCOME! You hungry? OF COURSE you hungry! Everyone hungry!",
                "Today's special: Grilled Trout with wild mushroom sauce!",
                "My restaurant is the BEST in Pine Valley! No argument!",
            ],
            "quest": [
                "Mamma mia! I have a BIG problem!",
                "My supplier didn't deliver! I need FRESH ingredients!",
                "Bring me 3 Fish and 2 Mushrooms, and I'll make you the BEST meal!",
                "Plus I'll pay you AND give you my spare Chef Outfit!",
            ],
            "quest_complete": [
                "MAGNIFICO! These ingredients are PERFECT!",
                "Here - a meal fit for a KING! And this chef outfit - you earned it!",
                "You're always welcome in my kitchen, my friend!",
            ],
        },
        gives_quest="chef_ingredients",
        can_trade=True,
        inventory=["steak", "burger", "fish_cooked"],
    )

    npcs["golf_guard"] = NPC(
        name="Security Guard Stan",
        description="A stern security guard checking passes at the golf course.",
        location_id="golf_course_entrance",
        dialogue={
            "default": [
                "This is a PRIVATE golf course. Members and guests only.",
                "No pass, no entry. Those are the rules.",
                "Nice day for golf, if you've got the pass for it.",
            ],
            "has_pass": [
                "VIP pass? Right this way, sir. Enjoy your game!",
                "The clubhouse is to the east. Pro shop's got everything you need.",
            ],
            "suspicious": [
                "Hold on... you don't look like any golfer I've ever seen.",
                "I'm going to have to ask you to leave. NOW.",
            ],
        },
        can_trade=False,
    )

    npcs["club_president"] = NPC(
        name="President Worthington III",
        description="An impossibly wealthy man in a blazer, sipping brandy.",
        location_id="golf_clubhouse",
        dialogue={
            "default": [
                "Ah, another member of the club! Splendid!",
                "I do say, the greens are in MAGNIFICENT condition today.",
                "Care for a round? I warn you, my handicap is quite formidable!",
            ],
            "quest": [
                "I say! I've lost my PRICELESS antique coin on the golf course!",
                "It must have fallen out during my last round. I'm DEVASTATED!",
                "Find it and I'll reward you HANDSOMELY! $200 and a VIP Pass!",
                "The VIP Pass grants access to... well, EVERYTHING!",
            ],
            "quest_complete": [
                "MY COIN! Oh, you wonderful, wonderful person!",
                "Here's $200 and a VIP Pass, as promised!",
                "You're always welcome at the clubhouse, friend!",
            ],
        },
        gives_quest="lost_coin",
        can_trade=False,
    )

    npcs["gas_station_attendant"] = NPC(
        name="Dave",
        description="A laid-back gas station attendant watching a tiny TV.",
        location_id="gas_station",
        dialogue={
            "default": [
                "*eyes glued to TV* ...yeah? Fill 'er up?",
                "Oh you want snacks? Help yourself, just pay at the counter.",
                "Did you hear about the sasquatch sightings? Crazy stuff.",
                "I've got the high score on that arcade machine. Try to beat it!",
            ],
        },
        can_trade=True,
        inventory=["energy_drink", "donut", "pizza_slice", "sandwich"],
    )

    npcs["snack_bar_worker"] = NPC(
        name="Lisa",
        description="A college student working the campground snack bar for summer.",
        location_id="snack_bar",
        dialogue={
            "default": [
                "Welcome to the snack bar! What can I get you?",
                "The burgers are pretty good here, if I do say so myself.",
                "We're hiring, by the way, if you know anyone looking for work.",
            ],
            "quest": [
                "Hey, between you and me, I could use some help.",
                "The ice machine broke and we're out of ice for the drinks.",
                "There's a bag of ice at the General Store. Can you grab it for me?",
                "I'll give you free burgers for a WEEK!",
            ],
            "quest_complete": [
                "You got the ice! You're a lifesaver!",
                "Here, have a burger on the house. Actually, have TWO!",
            ],
        },
        gives_quest="ice_run",
        can_trade=True,
        inventory=["burger", "energy_drink"],
    )

    return npcs


def build_quests():
    """Return all quests in the game."""
    quests = {}

    quests["bear_patrol"] = Quest(
        quest_id="bear_patrol",
        name="Bear Patrol",
        description="Ranger Rick needs you to chase off a bear near Campsite B.",
        steps=[
            "Talk to Ranger Rick at the Ranger Station",
            "Go to Campsite B and find the bear",
            "Chase off the bear (use the 'scare' action)",
            "Return to Ranger Rick for your reward",
        ],
        reward_money=50,
        reward_items=["ranger_station_key"],
    )

    quests["lucky_lure"] = Quest(
        quest_id="lucky_lure",
        name="The Lucky Lure",
        description="Old Pete lost his lucky fishing lure near the Berry Bushes.",
        steps=[
            "Talk to Old Pete at the Marina",
            "Search the Berry Bushes area for the lucky lure",
            "Return the lure to Old Pete",
        ],
        reward_money=0,
        reward_items=["fishing_rod"],
    )

    quests["chef_ingredients"] = Quest(
        quest_id="chef_ingredients",
        name="Fresh Ingredients",
        description="Chef Bruno needs 3 Raw Fish and 2 Forest Mushrooms.",
        steps=[
            "Talk to Chef Bruno at the Restaurant",
            "Catch 3 fish (need fishing rod + go to Fishing Lake)",
            "Find 2 mushrooms in the Deep Forest",
            "Bring ingredients to Chef Bruno",
        ],
        reward_money=75,
        reward_items=["chef_outfit", "steak"],
        prerequisite="lucky_lure",
    )

    quests["lost_coin"] = Quest(
        quest_id="lost_coin",
        name="The Lost Coin",
        description="President Worthington III lost an antique coin on the golf course.",
        steps=[
            "Talk to President Worthington at the Golf Clubhouse",
            "Search the Golf Course for the antique coin",
            "Return the coin to the President",
        ],
        reward_money=200,
        reward_items=["vip_pass"],
    )

    quests["ice_run"] = Quest(
        quest_id="ice_run",
        name="Ice Run",
        description="Lisa at the Snack Bar needs a bag of ice from the General Store.",
        steps=[
            "Talk to Lisa at the Snack Bar",
            "Go to the General Store and buy ice",
            "Bring the ice back to Lisa",
        ],
        reward_money=0,
        reward_items=["burger", "burger"],
    )

    quests["treasure_hunt"] = Quest(
        quest_id="treasure_hunt",
        name="The Hidden Treasure",
        description="Find the legendary treasure hidden somewhere in the park!",
        steps=[
            "Find the Treasure Map (hidden in the Deep Forest)",
            "Decipher the map clues",
            "Get a boat to reach the Mysterious Island",
            "Dig up the treasure on the island!",
        ],
        reward_money=500,
        reward_items=["antique_coin"],
    )

    quests["main_story"] = Quest(
        quest_id="main_story",
        name="The Great Feast",
        description=(
            "Prepare the ULTIMATE feast! Collect the finest foods from across "
            "Pine Valley to throw the greatest Sasquatch dinner party ever!"
        ),
        steps=[
            "Collect a Steak from the Restaurant",
            "Collect Honey from the Berry Bushes",
            "Catch a fish and cook it",
            "Find a Picnic Basket from the campground",
            "Collect berries and mushrooms from the forest",
            "Return everything to your cave for THE FEAST!",
        ],
        reward_money=0,
        reward_items=[],
    )

    return quests
