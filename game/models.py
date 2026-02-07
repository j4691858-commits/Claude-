"""Core data models for the Sneaky Sasquatch adventure game."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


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
        "sneaking": 1,
        "fishing": 1,
        "cooking": 1,
        "driving": 1,
        "golf": 1,
    })
    day: int = 1
    time_of_day: TimeOfDay = TimeOfDay.MORNING
    times_caught: int = 0
    items_stolen: int = 0
    fish_caught: int = 0
    races_won: int = 0
    discovered_locations: list = field(default_factory=lambda: ["sasquatch_cave"])
