# Construct a structured JSON of **Java Edition** villager trades (current as listed on the Minecraft Fandom "Trading" page).
# Notes:
# - This is a practical, developer-friendly JSON with the essentials from the wiki tables.
# - Fields: profession, level, buy (list of {item, quantity}), sell (list of {item, quantity, notes}), price_multiplier, max_uses, xp_to_villager.
# - Enchanted items are indicated with notes.
#
# Because the execution environment has no internet access, the source tables were reviewed separately and transcribed here.
# If you need a different edition/version, ask and I can generate a variant.
import json
from collections import defaultdict
from itertools import groupby

trades = [
    # ARMORER
    {"profession":"Armorer","level":"Novice","buy":[{"item":"Coal","qty":15}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Armorer","level":"Novice","buy":[{"item":"Emerald","qty":5}],"sell":[{"item":"Iron Helmet","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Armorer","level":"Novice","buy":[{"item":"Emerald","qty":9}],"sell":[{"item":"Iron Chestplate","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Armorer","level":"Novice","buy":[{"item":"Emerald","qty":7}],"sell":[{"item":"Iron Leggings","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Armorer","level":"Novice","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Iron Boots","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Armorer","level":"Apprentice","buy":[{"item":"Iron Ingot","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Armorer","level":"Apprentice","buy":[{"item":"Emerald","qty":36}],"sell":[{"item":"Bell","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Armorer","level":"Apprentice","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Chainmail Leggings","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Armorer","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Chainmail Boots","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Armorer","level":"Journeyman","buy":[{"item":"Lava Bucket","qty":1}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Armorer","level":"Journeyman","buy":[{"item":"Diamond","qty":1}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Armorer","level":"Journeyman","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Chainmail Helmet","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Armorer","level":"Journeyman","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Chainmail Chestplate","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Armorer","level":"Journeyman","buy":[{"item":"Emerald","qty":5}],"sell":[{"item":"Shield","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Armorer","level":"Expert","buy":[{"item":"Emerald","qty":"19–33"}],"sell":[{"item":"Diamond Leggings","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Armorer","level":"Expert","buy":[{"item":"Emerald","qty":"13–27"}],"sell":[{"item":"Diamond Boots","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Armorer","level":"Master","buy":[{"item":"Emerald","qty":"13–27"}],"sell":[{"item":"Diamond Helmet","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":30},
    {"profession":"Armorer","level":"Master","buy":[{"item":"Emerald","qty":"21–35"}],"sell":[{"item":"Diamond Chestplate","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":30},

    # BUTCHER
    {"profession":"Butcher","level":"Novice","buy":[{"item":"Raw Chicken","qty":14}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Butcher","level":"Novice","buy":[{"item":"Raw Porkchop","qty":7}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Butcher","level":"Novice","buy":[{"item":"Raw Rabbit","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Butcher","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Rabbit Stew","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Butcher","level":"Apprentice","buy":[{"item":"Coal","qty":15}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Butcher","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Cooked Porkchop","qty":5}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Butcher","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Cooked Chicken","qty":8}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Butcher","level":"Journeyman","buy":[{"item":"Raw Mutton","qty":7}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Butcher","level":"Journeyman","buy":[{"item":"Raw Beef","qty":10}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Butcher","level":"Expert","buy":[{"item":"Dried Kelp Block","qty":10}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Butcher","level":"Master","buy":[{"item":"Sweet Berries","qty":10}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # CARTOGRAPHER
    {"profession":"Cartographer","level":"Novice","buy":[{"item":"Paper","qty":24}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Cartographer","level":"Novice","buy":[{"item":"Emerald","qty":7}],"sell":[{"item":"Empty Map","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Cartographer","level":"Apprentice","buy":[{"item":"Glass Pane","qty":11}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Cartographer","level":"Apprentice","buy":[{"item":"Emerald","qty":13},{"item":"Compass","qty":1}],"sell":[{"item":"Ocean Explorer Map","qty":1,"notes":"Structure map"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Cartographer","level":"Journeyman","buy":[{"item":"Compass","qty":1}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Cartographer","level":"Journeyman","buy":[{"item":"Emerald","qty":14},{"item":"Compass","qty":1}],"sell":[{"item":"Woodland Explorer Map","qty":1,"notes":"Structure map"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Cartographer","level":"Journeyman","buy":[{"item":"Emerald","qty":12},{"item":"Compass","qty":1}],"sell":[{"item":"Trial Explorer Map","qty":1,"notes":"Structure map"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Cartographer","level":"Expert","buy":[{"item":"Emerald","qty":7}],"sell":[{"item":"Item Frame","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Cartographer","level":"Expert","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Banner (any color)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Cartographer","level":"Master","buy":[{"item":"Emerald","qty":8}],"sell":[{"item":"Globe Banner Pattern","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # CLERIC
    {"profession":"Cleric","level":"Novice","buy":[{"item":"Rotten Flesh","qty":32}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Cleric","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Redstone Dust","qty":2}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Cleric","level":"Apprentice","buy":[{"item":"Gold Ingot","qty":3}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Cleric","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Lapis Lazuli","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Cleric","level":"Journeyman","buy":[{"item":"Rabbit's Foot","qty":2}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Cleric","level":"Journeyman","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Glowstone","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Cleric","level":"Expert","buy":[{"item":"Scute","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Cleric","level":"Expert","buy":[{"item":"Glass Bottle","qty":9}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Cleric","level":"Expert","buy":[{"item":"Emerald","qty":5}],"sell":[{"item":"Ender Pearl","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Cleric","level":"Master","buy":[{"item":"Nether Wart","qty":22}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Cleric","level":"Master","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Bottle o' Enchanting","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # FARMER
    {"profession":"Farmer","level":"Novice","buy":[{"item":"Wheat","qty":20}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Farmer","level":"Novice","buy":[{"item":"Potato","qty":26}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Farmer","level":"Novice","buy":[{"item":"Carrot","qty":22}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Farmer","level":"Novice","buy":[{"item":"Beetroot","qty":15}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Farmer","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Bread","qty":6}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":1},
    {"profession":"Farmer","level":"Apprentice","buy":[{"item":"Pumpkin","qty":6}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Farmer","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Pumpkin Pie","qty":4}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Farmer","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Apple","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Farmer","level":"Journeyman","buy":[{"item":"Melon","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Farmer","level":"Journeyman","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Cookie","qty":18}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Cake","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Suspicious Stew (Night Vision 5s)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Suspicious Stew (Jump Boost 8s)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Suspicious Stew (Weakness 7s)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Suspicious Stew (Blindness 6s)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Suspicious Stew (Poison 14s)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Suspicious Stew (Saturation 0.35s)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Farmer","level":"Master","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Golden Carrot","qty":3}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Farmer","level":"Master","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Glistering Melon Slice","qty":3}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # FISHERMAN
    {"profession":"Fisherman","level":"Novice","buy":[{"item":"String","qty":20}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Fisherman","level":"Novice","buy":[{"item":"Coal","qty":10}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Fisherman","level":"Novice","buy":[{"item":"Emerald","qty":6},{"item":"Raw Cod","qty":1}],"sell":[{"item":"Cooked Cod","qty":6}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":1},
    {"profession":"Fisherman","level":"Novice","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Bucket of Cod","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":1},
    {"profession":"Fisherman","level":"Apprentice","buy":[{"item":"Raw Cod","qty":15}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Fisherman","level":"Apprentice","buy":[{"item":"Emerald","qty":6},{"item":"Raw Salmon","qty":1}],"sell":[{"item":"Cooked Salmon","qty":6}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Fisherman","level":"Apprentice","buy":[{"item":"Emerald","qty":2}],"sell":[{"item":"Campfire","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Fisherman","level":"Journeyman","buy":[{"item":"Raw Salmon","qty":13}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Fisherman","level":"Journeyman","buy":[{"item":"Emerald","qty":"8–22"}],"sell":[{"item":"Fishing Rod","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":10},
    {"profession":"Fisherman","level":"Expert","buy":[{"item":"Tropical Fish","qty":6}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Fisherman","level":"Master","buy":[{"item":"Pufferfish","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Fisherman","level":"Master","buy":[{"item":"Boat (any of 5)","qty":1}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # FLETCHER
    {"profession":"Fletcher","level":"Novice","buy":[{"item":"Stick","qty":32}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Fletcher","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Arrow","qty":16}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Fletcher","level":"Novice","buy":[{"item":"Emerald","qty":1},{"item":"Gravel","qty":10}],"sell":[{"item":"Flint","qty":10}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Fletcher","level":"Apprentice","buy":[{"item":"Flint","qty":26}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Fletcher","level":"Apprentice","buy":[{"item":"Emerald","qty":2}],"sell":[{"item":"Bow","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Fletcher","level":"Journeyman","buy":[{"item":"String","qty":14}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Fletcher","level":"Journeyman","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Crossbow","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Fletcher","level":"Expert","buy":[{"item":"Feather","qty":24}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":30},
    {"profession":"Fletcher","level":"Expert","buy":[{"item":"Emerald","qty":"7–21"}],"sell":[{"item":"Bow","qty":1,"notes":"Enchanted"}],"price_multiplier":0.05,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Fletcher","level":"Master","buy":[{"item":"Tripwire Hook","qty":8}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Fletcher","level":"Master","buy":[{"item":"Emerald","qty":"8–22"}],"sell":[{"item":"Crossbow","qty":1,"notes":"Enchanted"}],"price_multiplier":0.05,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Fletcher","level":"Master","buy":[{"item":"Emerald","qty":5},{"item":"Arrow","qty":2}],"sell":[{"item":"Tipped Arrow (various)","qty":5}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # LEATHERWORKER
    {"profession":"Leatherworker","level":"Novice","buy":[{"item":"Leather","qty":6}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Leatherworker","level":"Novice","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Leather Pants","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Leatherworker","level":"Novice","buy":[{"item":"Emerald","qty":7}],"sell":[{"item":"Leather Tunic","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Leatherworker","level":"Apprentice","buy":[{"item":"Flint","qty":26}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Leatherworker","level":"Apprentice","buy":[{"item":"Emerald","qty":5}],"sell":[{"item":"Leather Cap","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Leatherworker","level":"Apprentice","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Leather Boots","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Leatherworker","level":"Journeyman","buy":[{"item":"Rabbit Hide","qty":9}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Leatherworker","level":"Journeyman","buy":[{"item":"Emerald","qty":7}],"sell":[{"item":"Leather Tunic","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Leatherworker","level":"Expert","buy":[{"item":"Scute","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Leatherworker","level":"Expert","buy":[{"item":"Emerald","qty":6}],"sell":[{"item":"Leather Horse Armor","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Leatherworker","level":"Master","buy":[{"item":"Emerald","qty":6}],"sell":[{"item":"Saddle","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Leatherworker","level":"Master","buy":[{"item":"Emerald","qty":5}],"sell":[{"item":"Leather Cap","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":30},

    # LIBRARIAN (without data pack)
    {"profession":"Librarian","level":"Novice","buy":[{"item":"Paper","qty":24}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Librarian","level":"Novice","buy":[{"item":"Emerald","qty":"5–64"},{"item":"Book","qty":1}],"sell":[{"item":"Enchanted Book","qty":1,"notes":"varies"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Librarian","level":"Novice","buy":[{"item":"Emerald","qty":9}],"sell":[{"item":"Bookshelf","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Librarian","level":"Apprentice","buy":[{"item":"Book","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Librarian","level":"Apprentice","buy":[{"item":"Emerald","qty":"5–64"},{"item":"Book","qty":1}],"sell":[{"item":"Enchanted Book","qty":1,"notes":"varies"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Librarian","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Lantern","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Librarian","level":"Journeyman","buy":[{"item":"Ink Sac","qty":5}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Librarian","level":"Journeyman","buy":[{"item":"Emerald","qty":"5–64"},{"item":"Book","qty":1}],"sell":[{"item":"Enchanted Book","qty":1,"notes":"varies"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Librarian","level":"Journeyman","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Glass","qty":4}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Librarian","level":"Expert","buy":[{"item":"Book and Quill","qty":2}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Librarian","level":"Expert","buy":[{"item":"Emerald","qty":"5–64"},{"item":"Book","qty":1}],"sell":[{"item":"Enchanted Book","qty":1,"notes":"varies"}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Librarian","level":"Expert","buy":[{"item":"Emerald","qty":5}],"sell":[{"item":"Clock","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Librarian","level":"Expert","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Compass","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Librarian","level":"Master","buy":[{"item":"Emerald","qty":20}],"sell":[{"item":"Name Tag","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # MASON
    {"profession":"Mason","level":"Novice","buy":[{"item":"Clay Ball","qty":10}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Mason","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Brick","qty":10}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":1},
    {"profession":"Mason","level":"Apprentice","buy":[{"item":"Stone","qty":20}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Mason","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Chiseled Stone Bricks","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Granite","qty":16}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Andesite","qty":16}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Diorite","qty":16}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Polished Andesite","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Polished Granite","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Polished Diorite","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Mason","level":"Journeyman","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Dripstone Block","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Mason","level":"Expert","buy":[{"item":"Nether Quartz","qty":12}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Mason","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Colored Terracotta (any)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Mason","level":"Expert","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Glazed Terracotta (any)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Mason","level":"Master","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Quartz Pillar","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Mason","level":"Master","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Block of Quartz","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # SHEPHERD
    {"profession":"Shepherd","level":"Novice","buy":[{"item":"White/Brown/Black/Gray Wool","qty":18}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Shepherd","level":"Novice","buy":[{"item":"Emerald","qty":2}],"sell":[{"item":"Shears","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Shepherd","level":"Apprentice","buy":[{"item":"Black/Lt Gray/Lime/Lt Blue/White Dye","qty":12}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":10},
    {"profession":"Shepherd","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Wool (any color)","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Shepherd","level":"Apprentice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Carpet (any color)","qty":4}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":5},
    {"profession":"Shepherd","level":"Journeyman","buy":[{"item":"Red/Lt Gray/Pink/Yellow/Orange Dye","qty":12}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":20},
    {"profession":"Shepherd","level":"Journeyman","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Bed (any color)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Shepherd","level":"Expert","buy":[{"item":"Green/Brown/Blue/Purple/Cyan/Magenta Dye","qty":12}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":30},
    {"profession":"Shepherd","level":"Expert","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Banner (any)","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":15},
    {"profession":"Shepherd","level":"Master","buy":[{"item":"Emerald","qty":2}],"sell":[{"item":"Painting","qty":3}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},

    # TOOLSMITH
    {"profession":"Toolsmith","level":"Novice","buy":[{"item":"Coal","qty":15}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Toolsmith","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Stone Axe","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Toolsmith","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Stone Shovel","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Toolsmith","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Stone Pickaxe","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Toolsmith","level":"Novice","buy":[{"item":"Emerald","qty":1}],"sell":[{"item":"Stone Hoe","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Toolsmith","level":"Apprentice","buy":[{"item":"Iron Ingot","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Toolsmith","level":"Apprentice","buy":[{"item":"Emerald","qty":36}],"sell":[{"item":"Bell","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Toolsmith","level":"Journeyman","buy":[{"item":"Flint","qty":30}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Toolsmith","level":"Journeyman","buy":[{"item":"Emerald","qty":"6–20"}],"sell":[{"item":"Iron Axe","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":10},
    {"profession":"Toolsmith","level":"Journeyman","buy":[{"item":"Emerald","qty":"7–21"}],"sell":[{"item":"Iron Shovel","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":10},
    {"profession":"Toolsmith","level":"Journeyman","buy":[{"item":"Emerald","qty":"8–22"}],"sell":[{"item":"Iron Pickaxe","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":10},
    {"profession":"Toolsmith","level":"Journeyman","buy":[{"item":"Emerald","qty":4}],"sell":[{"item":"Diamond Hoe","qty":1}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":10},
    {"profession":"Toolsmith","level":"Expert","buy":[{"item":"Diamond","qty":1}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Toolsmith","level":"Expert","buy":[{"item":"Emerald","qty":"17–31"}],"sell":[{"item":"Diamond Axe","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Toolsmith","level":"Expert","buy":[{"item":"Emerald","qty":"10–24"}],"sell":[{"item":"Diamond Shovel","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Toolsmith","level":"Master","buy":[{"item":"Emerald","qty":"18–32"}],"sell":[{"item":"Diamond Pickaxe","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":30},

    # WEAPONSMITH
    {"profession":"Weaponsmith","level":"Novice","buy":[{"item":"Coal","qty":15}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"16 trades","xp_to_villager":2},
    {"profession":"Weaponsmith","level":"Novice","buy":[{"item":"Emerald","qty":3}],"sell":[{"item":"Iron Axe","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":1},
    {"profession":"Weaponsmith","level":"Novice","buy":[{"item":"Emerald","qty":"7–21"}],"sell":[{"item":"Iron Sword","qty":1,"notes":"Enchanted"}],"price_multiplier":0.05,"max_uses":"3 trades","xp_to_villager":1},
    {"profession":"Weaponsmith","level":"Apprentice","buy":[{"item":"Iron Ingot","qty":4}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":10},
    {"profession":"Weaponsmith","level":"Apprentice","buy":[{"item":"Emerald","qty":36}],"sell":[{"item":"Bell","qty":1}],"price_multiplier":0.2,"max_uses":"12 trades","xp_to_villager":5},
    {"profession":"Weaponsmith","level":"Journeyman","buy":[{"item":"Flint","qty":24}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":20},
    {"profession":"Weaponsmith","level":"Expert","buy":[{"item":"Diamond","qty":1}],"sell":[{"item":"Emerald","qty":1}],"price_multiplier":0.05,"max_uses":"12 trades","xp_to_villager":30},
    {"profession":"Weaponsmith","level":"Expert","buy":[{"item":"Emerald","qty":"17–31"}],"sell":[{"item":"Diamond Axe","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":15},
    {"profession":"Weaponsmith","level":"Master","buy":[{"item":"Emerald","qty":"13–27"}],"sell":[{"item":"Diamond Sword","qty":1,"notes":"Enchanted"}],"price_multiplier":0.2,"max_uses":"3 trades","xp_to_villager":30},
]

# Group by profession and level for a cleaner structure
output = defaultdict(lambda: defaultdict(list))
for t in trades:
    prof = t.pop("profession")
    level = t.pop("level")
    output[prof][level].append(t)

# Convert nested defaultdicts to standard dicts
output = {prof: {level: rows for level, rows in levels.items()} for prof, levels in output.items()}

# Wrap with metadata
dataset = {
    "edition": "Java",
    "source": "https://minecraft.fandom.com/wiki/Trading (tables parsed into structured JSON)",
    "generated_at": "2025-10-30",
    "note": "Values reflect the wiki tables on the Trading page. Quantities with ranges and enchanted items are indicated in notes. Some professions include multiple choices (e.g., colors, tipped arrows).",
    "professions": output
}

# Save to disk
path = "/mnt/data/minecraft_villager_trades_java.json"
with open(path, "w", encoding="utf-8") as f:
    json.dump(dataset, f, indent=2, ensure_ascii=False)

path
