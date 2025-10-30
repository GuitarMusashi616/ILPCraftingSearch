import numpy as np


class RecipeBook:
    def __init__(self, recipes):
        idx = {j for i,j in enumerate(recipes)}
        # each recipe is a column
    
