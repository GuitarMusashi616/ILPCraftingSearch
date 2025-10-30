import pickle

data = {}

with open('reagent_counts.txt') as f:
    for line in f.readlines():
        count, item = line.split()
        data[item] = int(count)

with open('reagent_count.pkl', 'wb') as f:
    pickle.dump(data, f)
