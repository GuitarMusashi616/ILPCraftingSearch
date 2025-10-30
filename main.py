# pyright: basic

import json
from collections import Counter, deque
import pickle
from typing import Any, List, Dict, Set, Iterable, Optional, Union
import numpy as np
import cvxpy as cp
import time
import logging
from collections import defaultdict


RecipeJson = Dict[str, str | int | List[Dict[str, str]]]
RecipesJson = List[RecipeJson]
IngredientsJson = List[Dict[str, str]]
TagsJson = Dict[str, List[str]]

logging.basicConfig(filename="log.txt", filemode='w', level=logging.WARNING)

def get_recipes() -> RecipesJson:
    return json.load(open('recipes.json'))

def get_tags() -> TagsJson:
    return json.load(open('tags.json'))

def get_item_to_tags(tags: TagsJson) -> Dict[str, List[str]]:
    item_to_tags = {}
    for tag, items in tags.items():
        for item in items:
            if item not in item_to_tags:
                item_to_tags[item] = []
            item_to_tags[item].append(tag)
    return item_to_tags


def print_types(recipes: RecipesJson):
    types = Counter([x['type'] for x in recipes])
    for typ, num in types.most_common():
        print(f'{num}:\t{typ}')

def print_outputs(recipes: RecipesJson):
    types = Counter([x['outputDisplayName'] for x in recipes])
    lines = ""
    for typ, num in types.most_common():
        lines += f'{num}:\t{typ}\n'

    with open('outputs.txt', 'w') as f:
        f.write(lines)


def get_all_items(recipes: RecipesJson) -> Set[str]:
    items = set()
    for recipe in recipes:
        # Add the recipe's outputName
        if 'outputName' in recipe:
            items.add(recipe['outputName'])
        
        # Add all ingredient item or tag values
        for ing in recipe.get('ingredients', []): # type: ignore
            if isinstance(ing, dict):
                # Ingredients can have 'item' or 'tag' keys
                items.update(v for k, v in ing.items() if k in ('item', 'tag'))
    return items
            
def get_ids(all_items: Set[str]) -> Dict[str, int]:
    return {item:i for i,item in enumerate(all_items)}


def proper_ingredients(recipe) -> bool:
    for ing in recipe.get('ingredients', []):  # type: ignore
        if not isinstance(ing, dict):
            if not isinstance(ing, list):
                return False
            if len(ing) == 0:
                continue
            if len(ing) > 0:
                ing = ing[0]
            
        assert isinstance(ing, dict), f"{ing} should be a recipe now in:\n{recipe}"

        for k,v in ing.items():
            if k not in ('item', 'tag'):
                return False
            
    return True

def iter_ingredients(recipe):
    for ing in recipe.get('ingredients', []):  # type: ignore
        if isinstance(ing, list) and len(ing) > 0:
            ing = ing[0]
        if isinstance(ing, dict):
            for k, v in ing.items():
                if k not in ('item', 'tag'):
                    continue

                yield v

def make_matrix(recipes: RecipesJson, idx: Dict[str, int]) -> np.ndarray:
    n_items = len(idx)
    n_recipes = len(recipes)
    # Initialize stoichiometric matrix with zeros
    M = np.zeros((n_items, n_recipes), dtype=float)
    
    for j, recipe in enumerate(recipes):
        # Add +1 (product) for outputName
        if 'outputName' not in recipe:
            logging.warning(f"skipping recipe due to having no outputName: {recipe}")
            continue

        out_name = recipe['outputName']

        if out_name not in idx:
            logging.warning(f"skipping recipe: {out_name} due to having no corresponding id for output: {recipe}")
            continue

        if not proper_ingredients(recipe):
            logging.warning(f"skipping recipe: {recipe}\nhas weird ingredients: {recipe['ingredients']}")
            continue


        # Add -1 (reactants) for each ingredient
        ing_count = 0
        for ing in recipe.get('ingredients', []):  # type: ignore
            if isinstance(ing, list) and len(ing) > 0:
                logging.debug(f'FIX: {recipe}')
                ing = ing[0]
            if isinstance(ing, dict):
                for k, v in ing.items():

                    if k not in ('item', 'tag'):
                        logging.warning(f'{k} is not an item or tag for ingredients of {recipe}')
                        continue
                    
                    if v not in idx:
                        logging.warning(f'{v} has no corresponding id for {recipe}')
                        continue

                    M[idx[v], j] -= 1.0
                    ing_count += 1
        
        if ing_count > 0:
            M[idx[out_name],j] += recipe['outputAmount']
        else:
            logging.warning("only positive products\n:{recipe}")

    return M


def is_an_ingredient(item: str, ingredients: IngredientsJson) -> bool:
    for ingredient in ingredients:
        if not isinstance(ingredient, dict):
            continue
        for k, v in ingredient.items():
            if v == item:
                return True

    return False

def find_recipes_with_ing(item: str, recipes: RecipesJson):
    emerald_recipes = {
        x['outputName']: x for x in recipes if is_an_ingredient(item, x['ingredients']) # type: ignore
    }
    recipe_counts = {k:len(v) for k,v in emerald_recipes.items()}
    lst_counts = list((k,v) for k,v in recipe_counts.items())
    lst_counts.sort(key=lambda x: x[1], reverse=True)
    for item, count in lst_counts: # type: ignore
        print(f"{count}:\t{item}")
    return emerald_recipes
    
def find_recipe_for(for_item: str, recipes: RecipesJson):
    for recipe in recipes:
        if recipe['outputName'] != for_item:
            continue
        print(f"{recipe['outputAmount']}x {recipe['outputName']}")
        counts = Counter()
        for ingredient in recipe['ingredients']: # type: ignore
            if not isinstance(ingredient, dict):
                continue
            for k, v in ingredient.items():
                counts[v] += 1 # type: ignore
        for item, count in counts.most_common():
            print(f"{count}\t{item}")
        print()

def extend_recipes_with_tags(recipes: RecipesJson, tags: TagsJson):
    for tag, items in tags.items():
        for item in items:
            recipe = {
                'outputName': tag,
                'outputAmount':1,
                'outputDisplayName': tag.capitalize(),
                'type': 'crafting',
                'height': 3,
                'width': 3,
                'ingredients': [{'item': item}],
            }
            recipes.append(recipe)

def show_recipe(M, x, idx):
    name = {v:k for k,v in idx.items()}
    irecipes = [(irecipe, times) for irecipe, times in enumerate(x.value) if times]
    for irecipe, times in irecipes:
        print(f"{times}x {irecipe}")
        ings = [(ing_id, amount) for ing_id, amount in enumerate(M[:, irecipe]) if amount]
        for ing_id, amount in ings:
            print(f"{amount}\t{name[ing_id]}")

def remove_known_exploits(M):
    """0 out recipes that our exploitative"""

    # 1.0x 8538
    # -1.0    astralsorcery:starmetal
    # 9.0     astralsorcery:starmetal_ingot
    M[:, 8538] = 0

def counter_to_file(counter: Counter, filename: str = 'reagent_counts.txt'):
    lines = ""
    for item, count in counter.most_common():
        lines += f"{count}\t{item}\n"

    with open(filename, 'w') as f:
        f.write(lines)


def most_common_reagents(recipes):
    reagent_counts = Counter()
    for recipe in recipes:
        reagent_counts.update(iter_ingredients(recipe))
    return reagent_counts

def most_common_products(recipes):
    product_counts = Counter()
    for recipe in recipes:
        product_counts[recipe['outputName']] += recipe['outputAmount'] 

    return product_counts

def counter_to_weights(counter, idx):
    max_val = counter.most_common(1)[0][1]

    weights = np.full(len(idx), max_val)

    for item, count in counter.most_common():
        if item not in idx:
            continue
        weights[idx[item]] -= count
    
    return weights


# def backward_pass(M, idx, goal_item):
#     name = {v:k for k,v in idx.items()}
#     goal_id = np.int64(idx[goal_item])
#     queue = {goal_id}
#     explored = set()
#     all_recipes = set()

#     while queue:
#         curr_id = queue.pop()
#         explored.add(curr_id)

#         recipe_ids = np.where(M[curr_id, :] > 0)[0]

#         for recipe_id in recipe_ids:
#             all_recipes.add(recipe_id)

#         new_item_ids = np.where(np.any(M[:, recipe_ids] < 0, axis=1))[0]
#         for new_item_id in new_item_ids:
#             if new_item_id not in explored:
#                 queue.add(new_item_id)
#                 explored.add(new_item_id)
        
#     return explored, all_recipes


def filter_recipes(recipes: RecipesJson, goal_item: str):
    # only keep the one's that get you the goal item
    item_to_recipe = defaultdict(list) # type: ignore
    for recipe in recipes:
        item_to_recipe[recipe['outputName']].append(recipe) # type: ignore

    explored = set()
    explored_recipes = []

    queue = deque()
    queue.append(goal_item)
    explored.add(goal_item)

    while queue:
        item = queue.popleft()
        for recipe in item_to_recipe[item]:
            ing_count = 0
            for ing in iter_ingredients(recipe):
                ing_count += 1
                if ing not in explored:
                    queue.append(ing)
                    explored.add(ing)
            if ing_count > 0:
                explored_recipes.append(recipe)

    return explored_recipes

def get_weights(idx: Dict[str, int], name_of_goal_item: str, filename: str='reagent_count.pkl'):
    weights = np.zeros(len(idx))
    with open(filename, 'rb') as f:
        item_to_count = pickle.load(f)
        max_value = max(item_to_count.values())

        for item, idd in idx.items():
            weights[idd] = max_value - item_to_count[item]
        
        return np.delete(weights, idx[name_of_goal_item], axis=0)




    





def main():
    recipes_orig = get_recipes()
    recipes_orig = [recipe for recipe in recipes_orig if recipe['type'] == 'crafting']

    tags = get_tags()
    # item_to_tags = get_item_to_tags(tags)
    extend_recipes_with_tags(recipes_orig, tags)
    # print(recipes)
    name_of_goal_item = "computercraft:computer_normal"
    recipes = filter_recipes(recipes_orig, name_of_goal_item)

    all_items = get_all_items(recipes)
    idx = get_ids(all_items)
    M = make_matrix(recipes, idx)
    n,m = M.shape


    # Starting inventory (same as earlier run)

    s0 = np.zeros(n, dtype=int)
    s0[idx["minecraft:stone"]] = 20
    s0[idx["minecraft:glass"]] = 10
    s0[idx["minecraft:iron_ingot"]] = 10
    s0[idx["minecraft:oak_wood"]] = 10
    s0[idx["minecraft:redstone"]] = 10

    # s0 = cp.Variable(n, integer=True)

    # find_recipe_for(name_of_goal_item, recipes)
    # trimmed = backward_pass(M, idx, goal_item=name_of_goal_item)

    # remove_known_exploits(M)
    # out = most_common_reagents(recipes_orig)
    # old_weights = counter_to_weights(out, idx)

    # A = np.delete(M, idx[name_of_goal_item], axis=0)
    # g = M[idx[name_of_goal_item], :]

    # weights = get_weights(idx, name_of_goal_item)
    # weights = np.full(n, 100)
    # weights[idx['minecraft:oak_wood']] = 0
    # weights[idx['minecraft:stone']] = 0
    # weights[idx['minecraft:glass']] = 0
    # weights[idx['minecraft:redstone']] = 0
    # weights = np.delete(weights, idx[name_of_goal_item], axis=0)


    # Decision variables
    # x = cp.Variable(m, integer=True)      # reaction counts
    # s0 = cp.Variable(n, integer=True)      # reaction counts
    x = cp.Variable(m, integer=True)      # reaction counts
    # y = cp.Variable(1)                    # final torch count

    constraints = [
        x >= 0,                           # no negative reaction counts
        s0 + M @ x >= 0,                       # goal item must have 1 at the end
        (M @ x)[idx[name_of_goal_item]] >= 1,
        
        # s0[idx[name_of_goal_item]] + M[idx[name_of_goal_item], :] @ x >= 1,
        # y == s0[idx[name_of_goal_item]] + M[idx[name_of_goal_item], :] @ x,
        # M[idx[name_of_goal_item], :] @ x >= 1,
        # cp.max(M @ x >= 1)
        # y >= 0,
        # (M @ x).sum() >= 1,
    ]

    # prob = cp.Problem(cp.Maximize(y), constraints)
    prob = cp.Problem(cp.Minimize(x.sum()), constraints)

    start = time.time()
    result = prob.solve()
    elapsed = time.time() - start

    print(f"Result: {result}")
    print(f"Time: {elapsed:.4f} seconds")
    print(f"Status: {prob.status}")
    show_recipe(M, x, idx)
    print()

if __name__ == "__main__":
    main()