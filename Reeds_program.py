from math import sin ,cos, radians, pi,sqrt,atan2,asin,acos
from enum import Enum
from dataclasses import dataclass, replace
import matplotlib.pyplot as plt
from matplotlib.colors import is_color_like
import matplotlib.patches as mpatches
import numpy as np
import random

class Steering(Enum):
    Left = -1
    Straight = 0
    Right = 1

class Direction(Enum):
    Forward = 1
    Backward = -1

@dataclass(eq=True)
class path_class:
    parameter: float
    steering: Steering
    direction: Direction
    label: str

    @classmethod
    def create(cls,parameter,steering,direction,label):
        if parameter > 0:
            return cls(parameter,steering,direction,label)
        else:
            return cls(-parameter,steering,direction,label).reverseDirection()
    def reverseDirection(self):
        direction = Direction(-self.direction.value)
        return replace(self, direction=direction)
    def reverseSteering(self):
        steering = Steering(-self.steering.value)
        return replace(self,steering = steering)
    def addLabel(self, ext):
        label = self.label + ext
        return replace(self, label=label)
    def __repr__(self) -> str:
        return f'parameter: {self.parameter} steering: {self.steering} direction: {self.direction} label: {self.label}\n'

def M(theta):
    return (theta + pi) % (2 * pi) - pi


def R(x,y):
    r = sqrt(x*x +y*y)
    theta = atan2(y,x)
    return r,theta

def riversPathSteering(path:list[path_class]):
    new_path = [p.reverseSteering().addLabel("FordítottKormányzás") for p in path]
    return new_path

def riversPathDirection(path: list[path_class]):
    new_path = [p.reverseDirection().addLabel("FordítottIrány") for p in path]
    return new_path


def path1(x,y,phi):
    path = []
    phi = radians(phi)
    u,t = R(x-sin(phi),y-1+cos(phi))
    v = M(phi-t)
    
    path.append(path_class.create(t,Steering.Left,Direction.Forward,"path1")) 
    path.append(path_class.create(u,Steering.Straight,Direction.Forward,"path1"))
    path.append(path_class.create(v,Steering.Left,Direction.Forward,"path1"))
    return path
    
def path2(x,y,phi):
    path = []
    phi = radians(phi)
    u1,t1 = R(x+sin(phi),y-1-cos(phi))
    if u1 * u1 < 4:
        ...
    else:
        u = sqrt(u1*u1-4)
        T, theta = R(u,2)
        t = M(t1+theta)
        v = M(t-phi)
        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path2"))    
        path.append(path_class.create(u,Steering.Straight,Direction.Forward,"path2"))
        path.append(path_class.create(v,Steering.Right,Direction.Forward,"path2"))
    return path

def path3(x,y,phi):
    path = []
    phi = radians(phi)
    eps = x-sin(phi)
    eta = y-1+cos(phi)
    u1,theta = R(eps,eta)
    if u1>4:
        ...
    else:
        A = acos(u1/4)
        t = M(theta + pi/2 + A)
        u = M(pi - 2*A)
        v = M(phi - t - u)
    
        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path3")) 
        path.append(path_class.create(u,Steering.Right,Direction.Backward,"path3"))
        path.append(path_class.create(v,Steering.Left,Direction.Forward,"path3"))
    return path

def path4(x,y,phi):
    path = []
    phi = radians(phi)
    eps = x-sin(phi)
    eta = y-1+cos(phi)
    u1,theta = R(eps,eta)
    if u1>4:
        ...
    else:
        A = acos(u1 / 4)
        t = M(theta + pi/2 + A)
        u = M(pi - 2*A)
        v = M(t + u - phi)
    
        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path4")) 
        path.append(path_class.create(u,Steering.Right,Direction.Backward,"path4"))
        path.append(path_class.create(v,Steering.Left,Direction.Backward,"path4"))
    return path

def path5(x,y,phi):
    path = []
    phi = radians(phi)
    eps = x-sin(phi)
    eta = y-1+cos(phi)
    u1,theta = R(eps,eta)
    if u1>4:
        ...
    else:
        u = acos(1 - u1*u1/8)
        A = asin(2 * sin(u) / u1)
        t = M(theta + pi/2 - A)
        v = M(t - u - phi)
    
        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path5")) 
        path.append(path_class.create(u,Steering.Right,Direction.Forward,"path5"))
        path.append(path_class.create(v,Steering.Left,Direction.Backward,"path5"))
    return path

def path6(x,y,phi):
    path = []
    phi = radians(phi)
    xi = x + sin(phi)
    eta = y - 1 - cos(phi)
    rho, theta = R(xi, eta)

    if rho <= 4:
        if rho <= 2:
            A = acos((rho + 2) / 4)
            t = M(theta + pi/2 + A)
            u = M(A)
            v = M(phi - t + 2*u)
        else:
            A = acos((rho - 2) / 4)
            t = M(theta + pi/2 - A)
            u = M(pi - A)
            v = M(phi - t + 2*u)
        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path6")) 
        path.append(path_class.create(u,Steering.Right,Direction.Forward,"path6"))
        path.append(path_class.create(u,Steering.Left,Direction.Backward,"path6"))
        path.append(path_class.create(v,Steering.Right,Direction.Backward,"path6"))
    return path

def path7(x,y,phi):
    path = []
    phi = radians(phi)
    xi = x + sin(phi)
    eta = y - 1 - cos(phi)
    rho, theta = R(xi, eta)
    u1 = (20 - rho*rho) / 16

    if rho <= 6 and 0 <= u1 <= 1:
        u = acos(u1)
        A = asin(2 * sin(u) / rho)
        t = M(theta + pi/2 + A)
        v = M(t - phi)

        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path7")) 
        path.append(path_class.create(u,Steering.Right,Direction.Backward,"path7"))
        path.append(path_class.create(u,Steering.Left,Direction.Backward,"path7"))
        path.append(path_class.create(v,Steering.Right,Direction.Forward,"path7"))
    return path

def path8(x,y,phi):
    path = []
    phi = radians(phi)   
    eps = x - sin(phi)
    eta = y - 1 + cos(phi)
    u1, theta = R(eps, eta)

    if u1 >= 2:
        u = sqrt(u1*u1 - 4) - 2
        A = atan2(2, u+2)
        t = M(theta + pi/2 + A)
        v = M(t - phi + pi/2)
        path.append(path_class.create(t,Steering.Left,Direction.Forward,"path8")) 
        path.append(path_class.create(pi/2,Steering.Right,Direction.Backward,"path8"))
        path.append(path_class.create(u,Steering.Straight,Direction.Backward,"path8"))
        path.append(path_class.create(v,Steering.Left,Direction.Backward,"path8"))
    return path

def path9(x, y, phi):
    phi = radians(phi)
    path = []

    eps = x - sin(phi)
    eta = y - 1 + cos(phi)
    u1, theta = R(eps, eta)

    if u1 >= 2:
        u = sqrt(u1*u1 - 4) - 2
        A = atan2(u+2, 2)
        t = M(theta + pi/2 - A)
        v = M(t - phi - pi/2)

        path.append(path_class.create(t, Steering.Left, Direction.Forward,"path9"))
        path.append(path_class.create(u, Steering.Straight, Direction.Forward,"path9"))
        path.append(path_class.create(pi/2, Steering.Right, Direction.Forward,"path9"))
        path.append(path_class.create(v, Steering.Left, Direction.Backward,"path9"))

    return path

def path10(x, y, phi):
    phi = radians(phi)
    path = []

    eps = x + sin(phi)
    eta = y - 1 - cos(phi)
    u1, theta = R(eps, eta)

    if u1 >= 2:
        t = M(theta + pi/2)
        u = u1 - 2
        v = M(phi - t - pi/2)

        path.append(path_class.create(t, Steering.Left, Direction.Forward,"path10"))
        path.append(path_class.create(pi/2, Steering.Right, Direction.Backward,"path10"))
        path.append(path_class.create(u, Steering.Straight, Direction.Backward,"path10"))
        path.append(path_class.create(v, Steering.Right, Direction.Backward,"path10"))

    return path

def path11(x, y, phi):
    phi = radians(phi)
    path = []
    eps = x + sin(phi)
    eta = y - 1 - cos(phi)
    u1,theta = R(eps,eta) 

    if u1 >= 2:
        t = theta
        u = u1 - 2
        v = M(phi - t - pi/2)

        path.append(path_class.create(t, Steering.Left, Direction.Forward,"path11"))
        path.append(path_class.create(u, Steering.Straight, Direction.Forward,"path11"))
        path.append(path_class.create(pi/2, Steering.Left, Direction.Forward,"path11"))
        path.append(path_class.create(v, Steering.Right, Direction.Backward,"path11"))

    return path

def path12(x, y, phi):
    phi = radians(phi)
    path = []

    xi = x + sin(phi)
    eta = y - 1 - cos(phi)
    rho, theta = R(xi, eta)

    if rho >= 4:
        u = sqrt(rho*rho - 4) - 4
        A = atan2(2, u+4)
        t = M(theta + pi/2 + A)
        v = M(t - phi)

        path.append(path_class.create(t, Steering.Left, Direction.Forward,"path12"))
        path.append(path_class.create(pi/2, Steering.Right, Direction.Backward,"path12"))
        path.append(path_class.create(u, Steering.Straight, Direction.Backward,"path12"))
        path.append(path_class.create(pi/2, Steering.Left, Direction.Backward,"path12"))
        path.append(path_class.create(v, Steering.Right, Direction.Forward,"path12"))   

    return path

Path_functions = [path1,path2,path3,path4,path5,path6,path7,path8,path9,path10,path11,path12]

def getAllPaths(x,y,angle):
    paths = []
    for pathF in Path_functions:
        paths.extend(getPaths(x,y,angle,pathF))

    return paths

def getPaths(x,y,angle,pathF):
    paths = []
    paths.append(pathF(x,y,angle))
    paths.append(riversPathSteering(pathF(x,-y,-angle)))
    paths.append(riversPathDirection(pathF(-x,y,-angle)))
    paths.append(riversPathSteering(riversPathDirection(pathF(-x,-y,angle))))
    for i in range(len(paths)):
        paths[i] = list(filter(lambda e: e.parameter != 0, paths[i]))
    paths = [path for path in paths if path]
    return paths

def pathscore(path):
    return sum(e.parameter if e.direction==Direction.Forward else e.parameter*2 for e in path)

def getBestPath(start, end, radius):
    x1 ,y1 ,t1 = change_of_basis(start,end)
    paths = getAllPaths(x1/radius,y1/radius,t1)
    return min(paths, key=pathscore)

LegendLine = []
def getPath(start, end, radius,Path):
    global LegendLine
    LegendLine = []
    x1 ,y1 ,t1 = change_of_basis(start,end)
    paths = Path(x1/radius,y1/radius,t1)
    return paths




    


def get_random_color():
    letters = '0123456789ABCDEF'
    color = '#'
    for i in range(6):
        color += letters[random.randint(0, 15)]
    return color


def adjust_color(color,precent):
    color = color.lstrip('#')
    r, g, b = int(color[:2], 16), int(color[2:4], 16), int(color[4:], 16)

    
    def adjust_channel(channel):
        adjustment = 1-precent/100  
        new_channel = int(channel * adjustment)
        return max(0, min(new_channel, 255))  

    r = adjust_channel(r)
    g = adjust_channel(g)
    b = adjust_channel(b)

    return f"#{r:02X}{g:02X}{b:02X}"


def drawAllPaths(start,end,radius,color="Random",MarkerColor='r'):
    global LegendLine
    LegendLine = []
    x1 ,y1 ,t1 = change_of_basis(start,end)
    paths = getAllPaths(x1/radius,y1/radius,t1)
    if color[0] == "Random" : lineColor = adjust_color(get_random_color(),-25)
    else: lineColor = color[0]
    for j,p1 in enumerate(paths): 
            if color[0] == "Random" : lineColor = adjust_color(lineColor,25)
            if j%4 == 0:
                if color[0] == "Random" : lineColor = adjust_color(get_random_color(),-25)    
            draw_path(start,p1,color = [lineColor],radius= radius,MarkerColor=MarkerColor)
    

def drawBestPaths(start,end,radius,color="Random",MarkerColor='r'):
    global LegendLine
    LegendLine = []
    path = getBestPath(start,end,radius)
    if (color=="Random"): color = [get_random_color()]
    draw_path(start,path,color = color,radius= radius,MarkerColor=MarkerColor)
    return path

def change_of_basis(p1, p2):

    theta1 = radians(p1[2])
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    new_x = dx * cos(theta1) + dy * sin(theta1)
    new_y = -dx * sin(theta1) + dy * cos(theta1)
    new_theta = p2[2] - p1[2]
    return new_x, new_y, new_theta


def draw_path(pos,path,color =['r'], radius = 1, MarkerColor = 'r'):
    global LegendLine
    x, y, theta = pos
    theta = radians(pos[2])
    if (is_color_like(MarkerColor)):
        plt.plot(x, y, marker = 'o',c = MarkerColor,zorder=3)  
    plt.axis('equal')
    plt.grid(True)
    plt.xlabel('X pozíció')
    plt.ylabel('Y pozíció')
    
    for segment in path:
        LineColor = 'r'
        match color[0]:
            case "Steering":
                match segment.steering:
                    case Steering.Left:
                        
                        if(len(color) >=2 and is_color_like(color[1])):
                            LineColor = color[1]
                        else:
                            
                            LineColor = 'r'
                        pass
                    case Steering.Straight:
                        if(len(color) >=3 and is_color_like(color[2])):
                            LineColor = color[2]
                        else:
                            LineColor = '#FFD700'
                        pass
                    case Steering.Right:
                        if(len(color) >=4 and is_color_like(color[3])):
                            LineColor = color[3]
                        else:
                            LineColor = 'b'
                        pass
                    case _:
                        LineColor = 'r'
                        print("wrong direction")

            case "Direction":
                match segment.direction:
                    
                    case Direction.Forward:
                        if(len(color) >=2 and is_color_like(color[1])):
                            LineColor = color[1]
                        else:
                            LineColor = '#31a8d4'
                        pass
                        
                    case Direction.Backward:
                        if(len(color) >=3 and is_color_like(color[2])):
                            LineColor = color[2]
                        else:
                            LineColor = '#0f1385'
                        pass
                    case _:
                        LineColor = 'r'
                        print("wrong direction")
                    
                    
            case _:
                if (is_color_like(color[0])):
                    LineColor = color[0]
                else:
                    LineColor = 'r'

        if segment.steering == Steering.Straight:
            # Move in a straight line
            dx = segment.parameter * np.cos(theta) * segment.direction.value * radius
            dy = segment.parameter * np.sin(theta) * segment.direction.value * radius
            Line = plt.plot([x, x + dx], [y, y + dy], LineColor,linewidth=2)
            x, y = x + dx, y + dy
        else:
            angle_change = segment.parameter * segment.direction.value

            if segment.steering == Steering.Left:
                # Left turn 
                center_x = x - radius * np.sin(theta)
                center_y = y + radius * np.cos(theta)
                start_angle = theta - np.pi / 2
                end_angle = start_angle + angle_change
            elif segment.steering == Steering.Right:
                # Right turn 
                center_x = x + radius * np.sin(theta)
                center_y = y - radius * np.cos(theta)
                start_angle = theta + np.pi / 2
                end_angle = start_angle - angle_change


            angles = np.linspace(start_angle, end_angle, 100)
            arc_x = center_x + radius * np.cos(angles)
            arc_y = center_y + radius * np.sin(angles)
            Line = plt.plot(arc_x, arc_y, LineColor,linewidth=2)

            x, y = arc_x[-1], arc_y[-1]
            theta = (theta + angle_change) if segment.steering == Steering.Left else (theta - angle_change)
        plt.plot(x, y, marker = 'o',c = MarkerColor,zorder=3)  
        
    
    
    match color[0]:
            case "Steering":
                if(len(color) >=2 and is_color_like(color[1])):
                    LineColor = color[1]
                    LegendLine.append(mpatches.Patch(color=color[1], label='Balra Fordulas'))
                    
                else:
                    LineColor = 'r'
                    LegendLine.append(mpatches.Patch(color='r', label='Balra Fordulas'))




                if(len(color) >=4 and is_color_like(color[3])):
                    LineColor = color[3]
                    LegendLine.append(mpatches.Patch(color=color[3], label='Jobbra Fordulas'))

                else:
                    LineColor = 'b'
                    LegendLine.append(mpatches.Patch(color='b', label='Jobbra Fordulas'))

                pass
                    

            case "Direction":
                if(len(color) >=2 and is_color_like(color[1])):
                    LineColor = color[1]
                    LegendLine.append(mpatches.Patch(color=color[1], label='Elore'))

                else:
                    LineColor = '#31a8d4'
                    LegendLine.append(mpatches.Patch(color='#31a8d4', label='Elore'))


                if(len(color) >=3 and is_color_like(color[2])):
                    LineColor = color[2]
                    LegendLine.append(mpatches.Patch(color=color[2], label='Hatra'))

                else:
                    LineColor = '#0f1385' 
                    LegendLine.append(mpatches.Patch(color='#0f1385', label='Hatra'))

                pass    
                    
            case _:
                if (is_color_like(color[0])):
                    LineColor = color[0]
                    if(path[0].label != ""):
                        LegendLine.append(mpatches.Patch(color=color[0], label=path[0].label))
                    else: LegendLine.append(mpatches.Patch(color=color[0], label='Utvonal'))
                else:
                    LineColor = 'r'
                    LegendLine.append(mpatches.Patch(color='r', label='Utvonal'))

    plt.legend(handles=LegendLine,loc='center left', bbox_to_anchor=(1, 0.5))