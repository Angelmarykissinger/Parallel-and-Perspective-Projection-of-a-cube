import pygame
import math
import sys

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 1200, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Parallel vs Perspective Projection of a Cube")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

BABY_PINK = (255, 182, 193)
OLIVE_GREEN = (168, 184, 137)
LIGHT_RED = (255, 114, 118)

FACE_COLORS = [BABY_PINK, OLIVE_GREEN, LIGHT_RED, OLIVE_GREEN,BABY_PINK, LIGHT_RED]

font = pygame.font.SysFont("Arial", 16)
small_font = pygame.font.SysFont("Arial", 12)


vertices = [
    [-1.0, -1.0, -1.0], [ 1.0, -1.0, -1.0], [ 1.0,  1.0, -1.0], [-1.0,  1.0, -1.0],
    [-1.0, -1.0,  1.0], [ 1.0, -1.0,  1.0], [ 1.0,  1.0,  1.0], [-1.0,  1.0,  1.0]
]

# Faces defined by vertex indices
faces = [
    (0, 1, 2, 3), # Back face
    (1, 5, 6, 2), # Right face
    (5, 4, 7, 6), # Front face
    (4, 0, 3, 7), # Left face
    (3, 2, 6, 7), # Top face
    (4, 5, 1, 0)  # Bottom face
]

def rotate_3d(point, angle_x, angle_y):
    # Rotate around Y axis
    x = point[0] * math.cos(angle_y) - point[2] * math.sin(angle_y)
    z = point[0] * math.sin(angle_y) + point[2] * math.cos(angle_y)
    y = point[1]
    
    # Rotate around X axis
    y_new = y * math.cos(angle_x) - z * math.sin(angle_x)
    z_new = y * math.sin(angle_x) + z * math.cos(angle_x)
    
    return [x, y_new, z_new]

def project_ortho(point, scale, offset_x, offset_y):
    # Parallel (Orthographic) projection: ignore z
    x = point[0] * scale + offset_x
    y = point[1] * scale + offset_y
    return (int(x), int(y))

def project_perspective(point, scale, offset_x, offset_y, distance):
    # Perspective projection
    # Prevent divide by zero if objects move too close to camera
    z = point[2] + distance
    f = distance / z if z != 0 else 1
    x = point[0] * scale * f + offset_x
    y = point[1] * scale * f + offset_y
    return (int(x), int(y))

def draw_cube(surface, verts, proj_type, offset_x, offset_y, scale, distance=3):
    # Create face data with average Z depth for Painters Algorithm
    face_data = []
    for i, face in enumerate(faces):
        # Calculate average Z of the face vertices to determine draw order
        avg_z = sum(verts[v][2] for v in face) / 4.0
        face_data.append((avg_z, face, FACE_COLORS[i]))
        
    # Sort faces by average Z depth, from farthest to nearest
    # Since camera looks from -Z to +Z, larger Z is farther away
    face_data.sort(key=lambda item: item[0], reverse=True)
    
    # Pre-calculate projected 2D coordinates for all vertices
    projected = []
    for v in verts:
        if proj_type == 'ortho' or proj_type == 'fixed':
            p = project_ortho(v, scale, offset_x, offset_y)
        elif proj_type == 'perspective':
            p = project_perspective(v, scale, offset_x, offset_y, distance)
        projected.append(p)
    
    # Draw faces
    for avg_z, face, color in face_data:
        poly_points = [projected[i] for i in face]
        pygame.draw.polygon(surface, color, poly_points)
        pygame.draw.polygon(surface, BLACK, poly_points, 2) # Outline for clarity
    
    # Draw vertex coordinates on top of faces
    for i, p in enumerate(projected):
        # Display the original theoretical coordinates string
        v_orig = vertices[i]
        label = f"({v_orig[0]},{v_orig[1]},{v_orig[2]})"
        
        # Optional: Add small circles at each vertex
        pygame.draw.circle(surface, WHITE, p, 3)
        
        text = small_font.render(label, True, WHITE)
        # Position slightly offset from the vertex
        surface.blit(text, (p[0] - text.get_width()//2, p[1] - text.get_height() - 5))

def draw_text(surface, text, x, y):
    img = font.render(text, True, WHITE)
    surface.blit(img, (x - img.get_width()//2, y))

def main():
    global screen
    clock = pygame.time.Clock()
    running = True

    angle_x = 0
    angle_y = 0
    
    # Fixed reference cube angles (isometric view)
    fixed_angle_x = 0.5
    fixed_angle_y = 0.8
    scale = 100
    
    # Animation settings
    auto_rotate = True
    rot_speed = 0.015

    fullscreen = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    auto_rotate = not auto_rotate
                elif event.key == pygame.K_ESCAPE:
                    if fullscreen:
                        fullscreen = False
                        screen = pygame.display.set_mode((WIDTH, HEIGHT))
                    else:
                        running = False
                elif event.key == pygame.K_F11 or (event.key == pygame.K_f and pygame.key.get_mods() & pygame.KMOD_CTRL):
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((WIDTH, HEIGHT))
                    
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            angle_y -= 0.05
        if keys[pygame.K_RIGHT]:
            angle_y += 0.05
        if keys[pygame.K_UP]:
            angle_x -= 0.05
        if keys[pygame.K_DOWN]:
            angle_x += 0.05

        if auto_rotate:
            angle_x += rot_speed
            angle_y += rot_speed

        screen.fill(BLACK)
        
        # Get actual screen dimensions in case we are in fullscreen
        current_w, current_h = screen.get_size()
        col1_x = current_w // 6
        col2_x = current_w // 2
        col3_x = current_w * 5 // 6
        
        # Draw section dividers
        pygame.draw.line(screen, WHITE, (current_w // 3, 0), (current_w // 3, current_h), 2)
        pygame.draw.line(screen, WHITE, (current_w * 2 // 3, 0), (current_w * 2 // 3, current_h), 2)
        
        # Titles for sections - moved to the very top with some space
        title_y = 30
        draw_text(screen, "Parallel Projection (Orthographic)", col1_x, title_y)
        draw_text(screen, "Reference Cube (Fixed View)", col2_x, title_y)
        draw_text(screen, "Perspective Projection", col3_x, title_y)
        
        # Calculate Y center for the cubes, giving space below the titles
        cube_y = current_h // 2 + 20
        
        # Key differences
        diff_y = current_h - 85
        small_font_text = pygame.font.SysFont("Arial", 14)
        
        # Parallel Diff
        p1 = small_font_text.render("Size is constant regardless of depth", True, WHITE)
        p2 = small_font_text.render("Parallel lines remain parallel", True, WHITE)
        screen.blit(p1, (col1_x - p1.get_width()//2, diff_y))
        screen.blit(p2, (col1_x - p2.get_width()//2, diff_y + 20))
        
        # Perspective Diff
        pr1 = small_font_text.render("Size decreases as depth increases", True, WHITE)
        pr2 = small_font_text.render("Parallel lines converge in distance", True, WHITE)
        screen.blit(pr1, (col3_x - pr1.get_width()//2, diff_y))
        screen.blit(pr2, (col3_x - pr2.get_width()//2, diff_y + 20))

        info_text = "Use Arrow Keys to rotate | SPACE to toggle Auto-rotation | F11 for Fullscreen"
        draw_text(screen, info_text, current_w // 2, current_h - 30)

        # 1. Prepare animated rotated vertices
        rotated_verts = [rotate_3d(v, angle_x, angle_y) for v in vertices]
        
        # 2. Prepare fixed vertices for center cube
        fixed_verts = [rotate_3d(v, fixed_angle_x, fixed_angle_y) for v in vertices]

        # Draw left: Parallel Projection
        draw_cube(screen, rotated_verts, 'ortho', col1_x, cube_y, scale)

        # Draw center: Fixed Reference Cube
        draw_cube(screen, fixed_verts, 'fixed', col2_x, cube_y, scale)
        
        # Draw right: Perspective Projection
        draw_cube(screen, rotated_verts, 'perspective', col3_x, cube_y, scale, distance=3.5)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
