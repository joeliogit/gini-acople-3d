# gini-acople-3d

Landing page con visor 3D interactivo de un acople roscado hexagonal impreso en 3D.

**Demo:** abrir `index.html` o servir con cualquier static server.

```bash
python3 -m http.server 8000
# luego: http://localhost:8000
```

## Stack

- **Visor 3D:** [`<model-viewer>`](https://modelviewer.dev/) (web component de Google)
- **Modelo:** `gini_piece.glb` (875 KB, glTF 2.0 binary, 22 476 vértices)
- **Frontend:** HTML + CSS + JS vanilla, sin build step
- **Tipografía:** Instrument Serif + JetBrains Mono (Google Fonts)
- **Modelado 3D:** [`trimesh`](https://trimesh.org) (Python) — paramétrico
- **Render previews:** [`pyrender`](https://pyrender.readthedocs.io) con backend EGL

## Estructura

```
.
├── index.html              Landing page completa
├── gini_piece.glb          Modelo 3D (para el visor)
├── anatomy_side.png        Render lateral con fondo oscuro (sección 01)
├── image.png               Foto real de la pieza fabricada (sección 03)
├── preview_*.png           Renders adicionales
├── build_model.py          Generador paramétrico del modelo (trimesh)
└── render_assets.py        Render offscreen de los previews (pyrender)
```

## Regenerar el modelo

```bash
python3 -m venv venv
./venv/bin/pip install numpy trimesh pygltflib scipy pyrender pyopengl pillow
./venv/bin/python build_model.py       # → gini_piece.glb
./venv/bin/python render_assets.py     # → anatomy_side.png + hero_34.png
```

Las dimensiones están como constantes en la parte superior de `build_model.py`.

## Pieza

| | |
|---|---|
| Longitud total | 89 mm |
| Ø Cuerpo | 76 mm |
| Hex (entre caras) | 52 mm |
| Rosca | M25 · paso 3.5 |
| Bore interior | 13 mm |
| Material | ABS negro mate |
| Proceso | FDM 0.20 mm |
