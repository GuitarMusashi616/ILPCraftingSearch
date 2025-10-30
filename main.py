# pyright: basic

import json
from collections import Counter
from typing import Any, List, Dict, Set
import numpy as np
import cvxpy as cp
import time

RecipeJson = Dict[str, str | int | List[Dict[str, str]]]
RecipesJson = List[RecipeJson]
IngredientsJson = List[Dict[str, str]]
TagsJson = Dict[str, List[str]]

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

def make_matrix(recipes: RecipesJson, idx: Dict[str, int]) -> np.ndarray:
    n_items = len(idx)
    n_recipes = len(recipes)
    # Initialize stoichiometric matrix with zeros
    M = np.zeros((n_items, n_recipes), dtype=float)
    
    for j, recipe in enumerate(recipes):
        # Add +1 (product) for outputName
        if 'outputName' in recipe:
            out_name = recipe['outputName']
            if out_name in idx:
                M[idx[out_name], j] += 1.0

        # Add -1 (reactants) for each ingredient
        for ing in recipe.get('ingredients', []):  # type: ignore
            if isinstance(ing, dict):
                for k, v in ing.items():
                    if k in ('item', 'tag') and v in idx:
                        M[idx[v], j] -= 1.0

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

def main():
    recipes = get_recipes()
    recipes = [recipe for recipe in recipes if recipe['type'] == 'crafting']
    tags = get_tags()
    item_to_tags = get_item_to_tags(tags)
    extend_recipes_with_tags(recipes, tags)
    # print(recipes)
    all_items = get_all_items(recipes)
    idx = get_ids(all_items)
    search_recipes = find_recipes_with_ing('minecraft:emerald', recipes)

    # print(idx)
    # use cases - is there any way to get a blaze rod?
    # what paths exist where my starting items are actually items I can go and get

    M = make_matrix(recipes, idx)
    n,m = M.shape
    # Starting inventory (same as earlier run)
    s0 = np.zeros(n, dtype=int)
    s0[idx["minecraft:stone"]] = 20
    s0[idx["minecraft:glass"]] = 10
    s0[idx["minecraft:iron_ingot"]] = 10
    s0[idx["minecraft:oak_wood"]] = 10
    s0[idx["minecraft:redstone"]] = 10

    name_of_goal_item = "computercraft:computer_normal"


    find_recipe_for(name_of_goal_item, recipes)

    # Decision variables
    x = cp.Variable(m, integer=True)      # reaction counts
    # y = cp.Variable(1)                    # final torch count

    constraints = [
        x >= 0,                           # no negative reaction counts
        s0 + M @ x >= 0,                  # end inventory must be nonnegative
        # y == s0[idx[name_of_goal_item]] + M[idx[name_of_goal_item], :] @ x,
        M[idx[name_of_goal_item], :] @ x >= 1,
        # y >= 0,
    ]

    # prob = cp.Problem(cp.Maximize(y), constraints)
    prob = cp.Problem(cp.Maximize(0), constraints)
    
    start = time.time()
    result = prob.solve()
    elapsed = time.time() - start

    print(f"Result: {result}")
    print(f"Time: {elapsed:.4f} seconds")
    print(f"Status: {prob.status}")
    show_recipe(M, x, idx)

if __name__ == "__main__":
    main()