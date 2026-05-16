"""Render preview offscreen del modelo para verificar geometria vs video."""
import os
os.environ['PYOPENGL_PLATFORM'] = 'egl'

import numpy as np
import trimesh
import pyrender
from PIL import Image


def look_at(eye, target, up=np.array([0, 0, 1.0])):
    f = target - eye
    f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    M = np.eye(4)
    M[:3, 0] = s
    M[:3, 1] = u
    M[:3, 2] = -f
    M[:3, 3] = eye
    return M


def render_view(mesh, eye, target, size=(900, 700), out='view.png'):
    pr_mesh = pyrender.Mesh.from_trimesh(mesh, smooth=True)
    scene = pyrender.Scene(bg_color=[0.96, 0.96, 0.97, 1.0],
                           ambient_light=[0.35, 0.35, 0.37])
    scene.add(pr_mesh)

    cam = pyrender.PerspectiveCamera(yfov=np.pi/4, aspectRatio=size[0]/size[1])
    scene.add(cam, pose=look_at(np.array(eye, float), np.array(target, float)))

    # Three-point lighting
    key = pyrender.DirectionalLight(color=[1, 0.97, 0.93], intensity=5.0)
    fill = pyrender.DirectionalLight(color=[0.85, 0.9, 1.0], intensity=2.5)
    rim = pyrender.DirectionalLight(color=[1, 1, 1], intensity=3.0)
    scene.add(key, pose=look_at(np.array([0.3, -0.3, 0.4]), np.array([0, 0, 0])))
    scene.add(fill, pose=look_at(np.array([-0.3, -0.2, 0.1]), np.array([0, 0, 0])))
    scene.add(rim, pose=look_at(np.array([-0.2, 0.3, 0.3]), np.array([0, 0, 0])))

    r = pyrender.OffscreenRenderer(*size)
    color, _ = r.render(scene)
    r.delete()
    Image.fromarray(color).save(out)
    return out


if __name__ == '__main__':
    mesh = trimesh.load('/home/joelio/Escritorio/proyecto gini/gini_piece.glb', force='mesh')
    print('bbox:', mesh.bounding_box.extents)
    print('center:', mesh.bounding_box.centroid)

    center = mesh.bounding_box.centroid
    radius = np.linalg.norm(mesh.bounding_box.extents) / 2

    # Vista 3/4 frontal
    eye1 = center + np.array([radius * 1.6, -radius * 1.8, radius * 1.0])
    render_view(mesh, eye1, center, out='/home/joelio/Escritorio/proyecto gini/preview_34.png')

    # Vista lateral pura
    eye2 = center + np.array([0, -radius * 2.4, 0])
    render_view(mesh, eye2, center, out='/home/joelio/Escritorio/proyecto gini/preview_side.png')

    # Vista frontal mirando a la rosca
    eye3 = center + np.array([radius * 2.4, 0, 0])
    render_view(mesh, eye3, center, out='/home/joelio/Escritorio/proyecto gini/preview_front.png')

    print('Rendered 3 views.')
