"""Construye el modelo 3D del acople roscado y lo exporta a GLB.

Eje axial = Z (consistente con trimesh.creation.revolve).
"""
import numpy as np
import trimesh
from trimesh.creation import revolve
from trimesh import transformations as tf

# Dimensiones (mm) — ajustadas tras ver image.png
R_BODY         = 38.0
R_BORE_LARGE   = 33.0
R_BODY_CHAMF   = 34.0    # radio en el borde chaflanado frontal del cuerpo
R_STEP         = 22.0    # cuello cilíndrico justo antes del hex
R_HEX_AF       = 26.0    # across-flats del hexágono (radio "menor" = af/2 ya está implícito por shape)
R_SHAFT        = 12.0    # eje liso entre hex y rosca
R_THREAD_MINOR = 10.0
R_THREAD_MAJOR = 12.5
R_BORE_SMALL   = 6.5

L_BODY         = 44.0
L_CHAMF        = 4.0     # altura del chaflán frontal del cuerpo
L_STEP         = 4.0
L_HEX          = 8.0
L_SHAFT        = 6.0
L_THREAD       = 26.0
T_TOP_WALL     = 5.0
THREAD_PITCH   = 3.5

Z0 = 0.0
Z_BODY_CHAMF_START = L_BODY - L_CHAMF
Z_BODY_TOP   = L_BODY
Z_STEP_TOP   = Z_BODY_TOP + L_STEP
Z_HEX_TOP    = Z_STEP_TOP + L_HEX
Z_SHAFT_TOP  = Z_HEX_TOP + L_SHAFT
Z_THREAD_TOP = Z_SHAFT_TOP + L_THREAD

# Perfil (r, z) revolucionado.
# Externo: cuerpo grande -> chaflán -> step -> [hex aparte] -> shaft liso -> [rosca aparte]
# Interno: cavidad grande -> wall -> bore pequeño hasta la punta.
profile = np.array([
    [R_BODY,           Z0],                       # 0  esquina inferior-exterior
    [R_BODY,           Z_BODY_CHAMF_START],       # 1  sube por el cuerpo
    [R_BODY_CHAMF,     Z_BODY_TOP],               # 2  chaflán frontal del cuerpo
    [R_STEP,           Z_BODY_TOP],               # 3  cara plana → entrada al cuello
    [R_STEP,           Z_STEP_TOP],               # 4  cuello cilíndrico (debajo del hex)
    [R_SHAFT,          Z_HEX_TOP],                # 5  cara superior del hex (perfil cilíndrico, el hex va aparte)
    [R_SHAFT,          Z_SHAFT_TOP],              # 6  eje liso
    [R_THREAD_MINOR,   Z_SHAFT_TOP + 0.5],        # 7  inicio rosca (perfil del minor; la helicoidal va encima)
    [R_THREAD_MINOR,   Z_THREAD_TOP],             # 8  fin rosca
    [R_THREAD_MINOR-1, Z_THREAD_TOP + 1.0],       # 9  chaflán de la punta
    [R_BORE_SMALL,     Z_THREAD_TOP + 1.0],       # 10 punta — boca del bore pequeño
    [R_BORE_SMALL,     Z_BODY_TOP + T_TOP_WALL],  # 11 baja por el bore pequeño (atraviesa hex, step, top wall)
    [R_BORE_LARGE,     Z_BODY_TOP + T_TOP_WALL - 1.0],  # 12 sale a la cavidad grande
    [R_BORE_LARGE,     Z0],                       # 13 baja la pared interior hasta abrir abajo
])

body_mesh = revolve(profile, sections=96)


def make_threaded_shaft(r_minor, r_major, pitch, length, n_theta=96, n_z=220):
    """Cilindro con rosca helicoidal (eje a lo largo de Z)."""
    theta = np.linspace(0, 2 * np.pi, n_theta, endpoint=False)
    z = np.linspace(0, length, n_z)
    TH, Z = np.meshgrid(theta, z, indexing='xy')
    phase = (Z - TH * pitch / (2 * np.pi)) % pitch
    bump = 1 - 2 * np.abs(phase / pitch - 0.5)
    bump = np.clip(bump, 0, 1) ** 1.15
    fade = (np.clip(z / pitch, 0, 1) * np.clip((length - z) / pitch, 0, 1))[:, None]
    bump = bump * fade
    R = r_minor + bump * (r_major - r_minor)
    X = R * np.cos(TH); Yc = R * np.sin(TH); Zc = Z
    vertices = np.stack([X.ravel(), Yc.ravel(), Zc.ravel()], axis=1)
    faces = []
    for i in range(n_z - 1):
        b, n = i * n_theta, (i + 1) * n_theta
        for j in range(n_theta):
            j2 = (j + 1) % n_theta
            faces.append([b + j, b + j2, n + j2])
            faces.append([b + j, n + j2, n + j])
    return trimesh.Trimesh(vertices=vertices, faces=np.array(faces), process=False)


thread_mesh = make_threaded_shaft(R_THREAD_MINOR, R_THREAD_MAJOR, THREAD_PITCH, L_THREAD - 1)
thread_mesh.apply_transform(tf.translation_matrix([0, 0, Z_SHAFT_TOP + 0.5]))


def make_hex_prism(across_flats, height, z_offset):
    """Prisma hexagonal centrado en el eje Z."""
    af = across_flats
    r = af / np.cos(np.pi / 6) / 2  # radio circunscripto (a los vértices)
    # 6 vértices abajo, 6 vértices arriba
    angles = np.linspace(0, 2 * np.pi, 6, endpoint=False) + np.pi / 6
    bot = np.stack([r * np.cos(angles), r * np.sin(angles), np.full(6, z_offset)], axis=1)
    top = np.stack([r * np.cos(angles), r * np.sin(angles), np.full(6, z_offset + height)], axis=1)
    verts = np.vstack([bot, top])
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        # lado (quad → 2 tri)
        faces.append([i, j, j + 6])
        faces.append([i, j + 6, i + 6])
    # tapas
    for i in range(1, 5):
        faces.append([0, i, i + 1])           # tapa abajo
        faces.append([6, 6 + i + 1, 6 + i])   # tapa arriba (normal opuesta)
    return trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=False)


hex_mesh = make_hex_prism(across_flats=2 * R_HEX_AF, height=L_HEX, z_offset=Z_STEP_TOP)

combined = trimesh.util.concatenate([body_mesh, hex_mesh, thread_mesh])

# Color: plástico negro mate
combined.visual = trimesh.visual.ColorVisuals(
    mesh=combined,
    face_colors=np.tile([20, 20, 24, 255], (len(combined.faces), 1)),
)

# Centrar
combined.apply_translation(-combined.bounding_box.centroid)
# Acostar (eje largo a lo largo de X mundial)
combined.apply_transform(tf.rotation_matrix(np.pi / 2, [0, 1, 0]))
# mm -> m
combined.apply_scale(0.001)

out_path = '/home/joelio/Escritorio/proyecto gini/gini_piece.glb'
combined.export(out_path)

print(f"OK  vertices={len(combined.vertices):,}  faces={len(combined.faces):,}")
print(f"    bbox(m)={combined.bounding_box.extents}")
print(f"    file   ={out_path}")
