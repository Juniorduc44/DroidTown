import bpy

# Define dimensions
WIDTH = 2.0
DEPTH = 1.0
HEIGHT = 3.0

# Remove any existing mesh objects
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        bpy.data.objects.remove(obj, do_unlink=True)

# Create Cube
bpy.ops.mesh.primitive_cube_add(size=1, location=(-2, 0, 0))
cube = bpy.context.object
cube.dimensions = (WIDTH, DEPTH, HEIGHT)

# Create Cylinder
bpy.ops.mesh.primitive_cylinder_add(
    radius=WIDTH / 2,
    depth=HEIGHT,
    location=(0, 0, 0)
)
cylinder = bpy.context.object

# Create Sphere
bpy.ops.mesh.primitive_uv_sphere_add(radius=WIDTH / 2, location=(2, 0, 0))
sphere = bpy.context.object

# Print confirmation
print(f"Cube: {cube.name}, Dimensions: {cube.dimensions}")
print(f"Cylinder: {cylinder.name}, Dimensions: {cylinder.dimensions}")
print(f"Sphere: {sphere.name}, Dimensions: {sphere.dimensions}")

