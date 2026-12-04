# bachjae

Jae's personal site: a static page with three design directions (Ink, Blaze, Signal), a 3D bust of Jae and nine 3D hobby models.

- `index.html`, `assets/`: the site. No build step; three.js loads from jsDelivr.
- `assets/models/`: meshopt-compressed GLB files exported from Blender.
- `blender/`: the Blender scripts that build the models (`python3 bust.py --out jae.glb`, `python3 hobbies.py --out hobbies.glb`, run with the `bpy` module).

Preview a direction with `#v=ink`, `#v=blaze` or `#v=signal`. The direction picker at the bottom is for choosing one and is removed before launch.
