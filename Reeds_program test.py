from Reeds_program import getBestPath, Direction
import time
import pandas as pd

# Tesztesetek definiálása
tests = [
    {'Teszt': 1, 'P0': [5, 5,   0], 'P1': [10,  7, 180], 'Útvonal típus': '-'},
    {'Teszt': 2, 'P0': [2, 3,  90], 'P1': [8,   3,  90], 'Útvonal típus': '-'},
    {'Teszt': 3, 'P0': [0, 0,  45], 'P1': [6,   6, -45], 'Útvonal típus': '-'},
    {'Teszt': 4, 'P0': [-2, 4, 135],'P1': [3,  -1, -90],'Útvonal típus': '-'},
    {'Teszt': 5, 'P0': [4, -2, -30],'P1': [12,  2,  30],'Útvonal típus': '-'},
]

radius = 4
results = []

for t in tests:
    start, end = t['P0'], t['P1']
    t0 = t0 = time.perf_counter_ns()
    best_path = getBestPath(start, end, radius)
    t1 = t1 = time.perf_counter_ns()

    # compute the human-readable sequence
    path_type = ''.join(
        f"{seg.steering.name[0]}{'+' if seg.direction==Direction.Forward else '-'}"
        for seg in best_path
    )

    total_length = sum(seg.parameter for seg in best_path) * radius

    results.append({
        'Teszt':              t['Teszt'],
        'Kiinduló (x,y,ϕ)':   tuple(start),
        'Cél (x,y,ϕ)':        tuple(end),
        'Hossz (m)':          round(total_length, 2),
        'Tervezési idő (ms)': (t1 - t0) / 1_000_000,
        'Legjobb útvonal':    path_type,
    })


# Eredmények DataFrame-be és kiíratás
df = pd.DataFrame(results)
print(df.to_string(index=False))
