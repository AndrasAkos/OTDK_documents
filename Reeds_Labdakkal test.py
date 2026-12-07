from Reeds_Labdakkal import *



P0 = [0,0,0]
PATH = [P0]

maxdist = 15.0
for _ in range(50):
         PATH.append((random.uniform(-maxdist,maxdist), random.uniform(-maxdist,maxdist), random.uniform(0,360)))


fig = plt.figure(figsize=(8, 8))

tic = time.perf_counter() # Start Time
ut1 = drawPathwBall(PATH,color =["Steering"], radius = 1, BallColor = '#FFD700')
toc = time.perf_counter() # End Time
print(f"Draw finished in {toc - tic:0.4f} seconds")

plt.legend(handles=LegendLine,loc='center left', bbox_to_anchor=(1, 0.5))



tic = time.perf_counter() # Start Time
ut2 = getPathwBall(PATH, radius = 1)
toc = time.perf_counter() # End Time
print(f"Build finished in {toc - tic:0.4f} seconds")

plt.show()