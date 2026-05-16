"""Renderiza assets PNG con fondo oscuro para el landing."""
import os
os.environ['PYOPENGL_PLATFORM'] = 'egl'
import numpy as np, trimesh, pyrender
from PIL import Image

def look_at(eye, target, up=np.array([0, 0, 1.0])):
    f = target - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    M = np.eye(4); M[:3, 0] = s; M[:3, 1] = u; M[:3, 2] = -f; M[:3, 3] = eye
    return M

def render(mesh, eye, target, size, out, bg=(0.04, 0.04, 0.05, 1)):
    pr = pyrender.Mesh.from_trimesh(mesh, smooth=True)
    sc = pyrender.Scene(bg_color=bg, ambient_light=[0.30, 0.30, 0.32])
    sc.add(pr)
    cam = pyrender.PerspectiveCamera(yfov=np.pi/5.5, aspectRatio=size[0]/size[1])
    sc.add(cam, pose=look_at(np.array(eye, float), np.array(target, float)))
    key  = pyrender.DirectionalLight(color=[1, 0.88, 0.72], intensity=5.5)
    fill = pyrender.DirectionalLight(color=[0.55, 0.7, 1.0], intensity=2.8)
    rim  = pyrender.DirectionalLight(color=[1, 0.5, 0.2], intensity=4.0)
    sc.add(key,  pose=look_at(np.array([0.3, -0.3, 0.4]), np.array([0,0,0])))
    sc.add(fill, pose=look_at(np.array([-0.4, -0.2, 0.05]), np.array([0,0,0])))
    sc.add(rim,  pose=look_at(np.array([-0.25, 0.4, 0.3]), np.array([0,0,0])))
    r = pyrender.OffscreenRenderer(*size)
    color, _ = r.render(sc); r.delete()
    Image.fromarray(color).save(out)

mesh = trimesh.load('/home/joelio/Escritorio/proyecto gini/gini_piece.glb', force='mesh')
c = mesh.bounding_box.centroid
rad = np.linalg.norm(mesh.bounding_box.extents)/2

# Vista lateral pura para la sección anatomía (fondo casi negro)
render(mesh, c + np.array([0, -rad*2.6, 0]), c,
       size=(1400, 900),
       out='/home/joelio/Escritorio/proyecto gini/anatomy_side.png')

# Hero 3/4 view, formato cuadrado, dark
render(mesh, c + np.array([rad*1.5, -rad*1.7, rad*0.9]), c,
       size=(1200, 1200),
       out='/home/joelio/Escritorio/proyecto gini/hero_34.png')

print('OK')
