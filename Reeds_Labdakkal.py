from Reeds_program import *
import time	

BallRadius = 0.5

def finnalPosition(path,theta):
    x,y,deg = path
    xf = x + BallRadius*cos(theta)
    yf = y + BallRadius*sin(theta)
    thetaf = degrees(atan2(y-yf,x-xf))
    return xf,yf,thetaf

def draw_circle(center, radius,BallColor):
    theta = np.linspace(0, 2 * np.pi, 100)

    x = center[0] + radius * np.cos(theta)
    y = center[1] + radius * np.sin(theta)

    plt.plot(x, y, color=BallColor)    


def drawPathwBall(PATH,color =['b'], radius = 1, BallColor = '#FFD700',MarkerColor = 'none'):
    viz = [0]
    def getPoints(viz):
        bestindex = -1
        dist = 99999999
        for i,p1 in enumerate(PATH):
            if dist > sqrt((p1[0]-PATH[viz[-1]][0])**2+(p1[1]-PATH[viz[-1]][1])**2) and i not in viz:
                bestindex = i
                dist = sqrt((p1[0]-PATH[viz[-1]][0])**2+(p1[1]-PATH[viz[-1]][1])**2)
        viz.append(bestindex)
        if len(PATH) != len(viz):
            return getPoints(viz)
        return viz
    getPoints(viz)
    NEWPATH = [PATH[i] for i in viz]
    PATH = NEWPATH
    path = []
    for i in range(len(PATH) - 1):
            if i==0:
                 path.append(drawBestPaths(PATH[i], finnalPosition(PATH[i+1],atan2(PATH[i][1]-PATH[i+1][1],PATH[i][0]-PATH[i+1][0])),color=color,radius=radius,MarkerColor=MarkerColor))
            else:
                 draw_circle((PATH[i][0],PATH[i][1]), BallRadius,BallColor)
                 path.append(drawBestPaths(finnalPosition(PATH[i],atan2(PATH[i-1][1]-PATH[i][1],PATH[i-1][0]-PATH[i][0])), finnalPosition(PATH[i+1],atan2(PATH[i][1]-PATH[i+1][1],PATH[i][0]-PATH[i+1][0])),color=color,radius=radius,MarkerColor=MarkerColor))
    draw_circle((PATH[-1][0],PATH[-1][1]), BallRadius,BallColor)
    global LegendLine
    LegendLine.append(mpatches.Patch(color=BallColor, label='Labda'))
    match color[0]:
            case "Steering":
                if(len(color) >=2 and is_color_like(color[1])):
                    LegendLine.append(mpatches.Patch(color=color[1], label='Balra Fordulas'))
                    
                else:
                    LegendLine.append(mpatches.Patch(color='r', label='Balra Fordulas'))

                if(len(color) >=3 and is_color_like(color[2])):
                    LegendLine.append(mpatches.Patch(color=color[2], label='Elore Haladas'))

                else:
                    LegendLine.append(mpatches.Patch(color='#FFD700', label='Elore Haladas'))


                if(len(color) >=4 and is_color_like(color[3])):
                    LegendLine.append(mpatches.Patch(color=color[3], label='Jobbra Fordulas'))

                else:
                    LegendLine.append(mpatches.Patch(color='b', label='Jobbra Fordulas'))

                pass
                    

            case "Direction":
                if(len(color) >=2 and is_color_like(color[1])):
                    LegendLine.append(mpatches.Patch(color=color[1], label='Elore'))

                else:
                    LegendLine.append(mpatches.Patch(color='#31a8d4', label='Elore'))


                if(len(color) >=3 and is_color_like(color[2])):
                    LegendLine.append(mpatches.Patch(color=color[2], label='Hatra'))

                else:
                    LegendLine.append(mpatches.Patch(color='#0f1385', label='Hatra'))

                pass    
                    
            case _:
                if (is_color_like(color[0])):
                    if(path[0].label != ""):
                        LegendLine.append(mpatches.Patch(color=color[0], label=path[0].label))
                    else: LegendLine.append(mpatches.Patch(color=color[0], label='Utvonal'))
                else:
                    LegendLine.append(mpatches.Patch(color='r', label='Utvonal'))
    return path

def getPathwBall(PATH, radius = 1):
    viz = [0]
    def getPoints(viz):
        bestindex = -1
        dist = 99999999
        for i,p1 in enumerate(PATH):
            if dist > sqrt((p1[0]-PATH[viz[-1]][0])**2+(p1[1]-PATH[viz[-1]][1])**2) and i not in viz:
                bestindex = i
                dist = sqrt((p1[0]-PATH[viz[-1]][0])**2+(p1[1]-PATH[viz[-1]][1])**2)
        viz.append(bestindex)
        if len(PATH) != len(viz):
            return getPoints(viz)
        return viz
    getPoints(viz)
    NEWPATH = [PATH[i] for i in viz]
    PATH = NEWPATH
    path = []
    for i in range(len(PATH) - 1):
            if i==0:
                 path.append(getBestPath(PATH[i], finnalPosition(PATH[i+1],atan2(PATH[i][1]-PATH[i+1][1],PATH[i][0]-PATH[i+1][0])),radius=radius))
            else:
                 path.append(getBestPath(finnalPosition(PATH[i],atan2(PATH[i-1][1]-PATH[i][1],PATH[i-1][0]-PATH[i][0])), finnalPosition(PATH[i+1],atan2(PATH[i][1]-PATH[i+1][1],PATH[i][0]-PATH[i+1][0])),radius=radius))
    return path





