"""JPG schreiben ohne OpenCV (die Blender-Umgebung hat keins): über Blenders eigene Bildfunktion"""
import numpy as np
import bpy


def schreibe(p, a):
    h, w = a.shape[:2]; n = f"aus_{w}_{h}"; i = bpy.data.images.get(n)
    if i is None: i = bpy.data.images.new(n, w, h, float_buffer=False); i.colorspace_settings.name = "Non-Color"
    q = np.ones((h, w, 4), "f4"); q[..., :3] = a[::-1]; i.pixels.foreach_set(q.ravel()); i.update(); i.filepath_raw = str(p); i.file_format = "JPEG"; i.save(quality=96)
