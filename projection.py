import pygame
import sys
import math

pygame.init()

WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cube Projection Visualizer")

clock = pygame.time.Clock()

# -------- Cube vertices (size = 1) --------

cube_points = [
    (-0.5, -0.5, -0.5),
    (0.5, -0.5, -0.5),
    (0.5, 0.5, -0.5),
    (-0.5, 0.5, -0.5),
    (-0.5, -0.5, 0.5),
    (0.5, -0.5, 0.5),
    (0.5, 0.5, 0.5),
    (-0.5, 0.5, 0.5)
]

edges = [
    (0,1),(1,2),(2,3),(3,0),
    (4,5),(5,6),(6,7),(7,4),
    (0,4),(1,5),(2,6),(3,7)
]

faces = [
    (0,1,2,3),
    (4,5,6,7),
    (0,1,5,4),
    (2,3,7,6),
    (1,2,6,5),
    (0,3,7,4)
]

base_colors = [
    (244, 204, 204), # Baby Pink
    (244, 204, 204),
    (217, 210, 233), # Lavender
    (217, 210, 233),
    (181, 201, 154), # Pastel Olive
    (181, 201, 154)
]

def get_shaded_color(color, points, face):
    p0, p1, p2 = points[face[0]], points[face[1]], points[face[2]]
    v1 = (p1[0]-p0[0], p1[1]-p0[1], p1[2]-p0[2])
    v2 = (p2[0]-p0[0], p2[1]-p0[1], p2[2]-p0[2])
    nx = v1[1]*v2[2] - v1[2]*v2[1]
    ny = v1[2]*v2[0] - v1[0]*v2[2]
    nz = v1[0]*v2[1] - v1[1]*v2[0]
    
    length = math.sqrt(nx*nx + ny*ny + nz*nz)
    if length == 0: length = 1
    nx, ny, nz = nx/length, ny/length, nz/length
    
    # Directional light from front-top-left
    lx, ly, lz = -0.5, -0.6, -0.6
    intensity = abs(nx*lx + ny*ly + nz*lz)
    
    # Ambient + Diffuse
    light = 0.5 + 0.5 * intensity
    
    return (min(255, int(color[0]*light)), 
            min(255, int(color[1]*light)), 
            min(255, int(color[2]*light)))

angle_x = 0
angle_y = 0

font_small = pygame.font.SysFont("Arial",14)
font_title = pygame.font.SysFont("Arial",22)

# -------- Rotation Functions --------

def rotate_x(point, angle):
    x,y,z = point
    cos = math.cos(angle)
    sin = math.sin(angle)

    y2 = y*cos - z*sin
    z2 = y*sin + z*cos

    return (x,y2,z2)

def rotate_y(point, angle):
    x,y,z = point
    cos = math.cos(angle)
    sin = math.sin(angle)

    x2 = x*cos + z*sin
    z2 = -x*sin + z*cos

    return (x2,y,z2)

# -------- Projection --------

def parallel_projection(point):
    x,y,z = point
    scale = 110
    return int(x*scale), int(y*scale)

def perspective_projection(point,d=3):
    x,y,z = point
    scale = 110
    factor = d/(d+z)
    return int(x*scale*factor), int(y*scale*factor)

# -------- Draw Axes --------

def draw_axes(project,offset):

    axes = [
        ((0,0,0),(1,0,0),(255,0,0),"X"),
        ((0,0,0),(0,1,0),(0,255,0),"Y"),
        ((0,0,0),(0,0,1),(0,0,255),"Z")
    ]

    for origin,end,color,label in axes:

        r1 = rotate_x(origin,angle_x)
        r1 = rotate_y(r1,angle_y)

        r2 = rotate_x(end,angle_x)
        r2 = rotate_y(r2,angle_y)

        p1 = project(r1)
        p2 = project(r2)

        x1 = p1[0]+offset
        y1 = p1[1]+HEIGHT//2

        x2 = p2[0]+offset
        y2 = p2[1]+HEIGHT//2

        pygame.draw.line(screen,color,(x1,y1),(x2,y2),3)

        text = font_small.render(label,True,color)
        screen.blit(text,(x2+5,y2))

# -------- Draw Cube --------

def draw_cube(project,offset,title,rot_points):

    projected=[]

    for p in rot_points:
        x,y = project(p)
        projected.append((x+offset,y+HEIGHT//2))

    # Face depth sorting (Painter's algorithm)
    face_depths = []
    for i, face in enumerate(faces):
        avg_z = sum(rot_points[v][2] for v in face) / 4.0
        face_depths.append((avg_z, i, face))
    
    face_depths.sort(key=lambda item: item[0], reverse=True)

    # draw faces
    for avg_z, i, face in face_depths:
        pts=[projected[v] for v in face]
        shaded_color = get_shaded_color(base_colors[i], rot_points, face)
        pygame.draw.polygon(screen,shaded_color,pts)

    # draw edges
    for edge in edges:
        pygame.draw.line(screen,(0,0,0),
        projected[edge[0]],projected[edge[1]],2)

    # draw coordinates
    for i,(x,y) in enumerate(projected):
        px,py,pz = rot_points[i]
        txt=f"({px:.1f},{py:.1f},{pz:.1f})"
        
        # text drop shadow for better visibility
        shadow = font_small.render(txt, True, (0, 0, 0))
        screen.blit(shadow, (x+5, y-3))
        
        label=font_small.render(txt,True,(255,255,255))
        screen.blit(label,(x+4,y-4))

    draw_axes(project,offset)

    text = font_title.render(title,True,(255,255,255))
    screen.blit(text,(offset-100,20))

# -------- Reference Cube (Fixed) --------

def draw_reference_cube(offset):

    fixed_x = 0.6
    fixed_y = 0.6

    rot=[]

    for p in cube_points:
        r=rotate_x(p,fixed_x)
        r=rotate_y(r,fixed_y)
        rot.append(r)

    projected=[]

    for p in rot:
        x,y = perspective_projection(p)
        projected.append((x+offset,y+HEIGHT//2))

    face_depths = []
    for i, face in enumerate(faces):
        avg_z = sum(rot[v][2] for v in face) / 4.0
        face_depths.append((avg_z, i, face))
    
    face_depths.sort(key=lambda item: item[0], reverse=True)

    for avg_z, i, face in face_depths:
        pts=[projected[v] for v in face]
        shaded_color = get_shaded_color(base_colors[i], rot, face)
        pygame.draw.polygon(screen,shaded_color,pts)

    for edge in edges:
        pygame.draw.line(screen,(0,0,0),
        projected[edge[0]],projected[edge[1]],2)

    text = font_title.render("Reference Cube",True,(255,255,255))
    screen.blit(text,(offset-90,20))

# -------- Main Loop --------

while True:

    screen.fill((25,25,35))

    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        angle_y -= 0.03

    if keys[pygame.K_RIGHT]:
        angle_y += 0.03

    if keys[pygame.K_UP]:
        angle_x -= 0.03

    if keys[pygame.K_DOWN]:
        angle_x += 0.03

    if keys[pygame.K_ESCAPE]:
        pygame.quit()
        sys.exit()

    # rotate cube
    rotated=[]

    for p in cube_points:
        r=rotate_x(p,angle_x)
        r=rotate_y(r,angle_y)
        rotated.append(r)

    # Draw 3 views
    draw_cube(parallel_projection,200,"Parallel Projection",rotated)

    draw_reference_cube(600)

    draw_cube(perspective_projection,1000,"Perspective Projection",rotated)

    info = font_small.render("Arrow Keys = Rotate Cube | ESC = Exit", True, (255,255,255))
    screen.blit(info,(WIDTH//2 - info.get_width()//2, HEIGHT - 40))

    # Compare Projections Text
    def draw_multiline(text_list, start_x, start_y, color):
        for i, line in enumerate(text_list):
            surf = font_small.render(line, True, color)
            screen.blit(surf, (start_x, start_y + i*20))

    draw_multiline([
        "Parallel Projection:",
        "- Size remains constant",
        "- Lines that are parallel in 3D",
        "  stay parallel in 2D",
        "- Good for exact measurements"
    ], 50, HEIGHT - 140, (200, 220, 255))
    
    draw_multiline([
        "Perspective Projection:",
        "- Objects appear smaller",
        "  as they move further away",
        "- Parallel lines converge towards",
        "  vanishing points",
        "- Mimics human vision"
    ], 850, HEIGHT - 140, (255, 220, 200))

    pygame.display.update()
    clock.tick(60)
