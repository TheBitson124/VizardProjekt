import viz
import vizfx
import vizshape
from PIL import Image

class ClickableObject:
    def __init__(self):
        pass
        
    def is_part(self, picked_node):
        current = picked_node
        while current and current.valid():
            if current == self.node:
                return True
            parents = current.getParents()
            if not parents:
                break
            current = parents[0]
        return False

    def click(self):
        pass

class RadioObject(ClickableObject):
    def __init__(self, model_path, pos, audio_data):
        self.node = vizfx.addChild(model_path, pos=pos)
        self.node.collideMesh()

        self.tracks =[]

        for path, volume in audio_data:
            audio = viz.addAudio(path)
            audio.volume(volume)
            self.tracks.append(audio)

        self.current_track = -1

    def click(self):
        for track in self.tracks:
            track.stop()

        self.current_track +=1

        if self.current_track >= len(self.tracks):
            self.current_track = -1
            print("Radio stoped")
        else:
            self.tracks[self.current_track].play()
            print("Radio played")
        
class PictureObject(ClickableObject):
    def __init__(self, model_path, pos, audio_path, image_path, flip_texture=True):
        # Tekstura najpierw – jej rozmiar to dokładnie to, co Vizard wyświetli
        self.image = viz.addTexture(image_path)
        img_w, img_h = self.image.getSize()[:2]
        if img_w <= 0 or img_h <= 0:
            raise ValueError("Nie można odczytać rozmiaru obrazu: %s" % image_path)
        image_ratio = float(img_w) / img_h

        # Tymczasowy odczyt wymiarów i środka lokalnego bez nadpisywania pozycji
        temp_node = viz.addChild(model_path)
        bbox = temp_node.getBoundingBox(viz.REL_LOCAL)
        size = [bbox.width, bbox.height, bbox.depth]
        center = list(bbox.center)
        temp_node.remove()

        print("MODEL:", model_path, "WIDTH:", size[0], "HEIGHT:", size[1], "DEPTH:", size[2])

        # Normalna płótna = najcieńsza oś (XY, YZ lub XZ)
        normal = size.index(min(size))
        plane_axes = [i for i in range(3) if i != normal]

        # Oś pionowa: Y na ścianie, Z w poziomie
        v_axis = 1 if 1 in plane_axes else 2
        h_axis = plane_axes[0] if plane_axes[1] == v_axis else plane_axes[1]

        model_ratio = size[h_axis] / size[v_axis]

        # Dopasowanie w ramach oryginalnego rozmiaru płótna (brak skali > 1.0)
        scale = [1.0, 1.0, 1.0]
        if image_ratio > model_ratio:
            scale[h_axis] = 1.0
            scale[v_axis] = model_ratio / image_ratio
        else:
            scale[v_axis] = 1.0
            scale[h_axis] = image_ratio / model_ratio

        # Kompensacja przesunięcia środka przy skalowaniu względem (0, 0, 0)
        adjusted_pos = [
            pos[0] + center[0] * (1.0 - scale[0]),
            pos[1] + center[1] * (1.0 - scale[1]),
            pos[2] + center[2] * (1.0 - scale[2]),
        ]

        self.node = viz.addChild(model_path, pos=adjusted_pos)
        self.node.setScale(scale)
        self.node.collideMesh()

        self.audio = viz.addAudio(audio_path) if audio_path else None
        self.node.texture(self.image)

        # Obrót tekstury o 180 stopni wokół środka UV
        if flip_texture:
            mat = viz.Matrix()
            mat.postTrans(-0.5, -0.5, 0)
            mat.postEuler(0, 0, 180)
            mat.postTrans(0.5, 0.5, 0)
            self.node.texmat(mat)
        
class SculptureObject(ClickableObject):
    def __init__(self, model_path, scene, slot, yaw=0):
        # slot: nazwa obiektu w scenie albo (srodek, rozmiar) w ukladzie swiata
        if isinstance(slot, str):
            box = scene.getBoundingBox(viz.ABS_GLOBAL, node=slot)
            center, size = list(box.center), list(box.size)
        else:
            center, size = slot

        self.node = vizfx.addChild(model_path)
        self.node.setEuler([yaw, 0, 0])
        box = self.node.getBoundingBox(viz.ABS_GLOBAL)

        scale = min(size[i] / box.size[i] for i in range(3) if box.size[i] > 0)
        self.node.setScale([scale] * 3)

        self.node.setPosition([
            center[0] - box.center[0] * scale,
            (center[1] - size[1] / 2.0) - (box.center[1] - box.size[1] / 2.0) * scale,
            center[2] - box.center[2] * scale,
        ])
        self.node.collideMesh()

        if isinstance(slot, str):
            scene.getChild(slot).visible(viz.OFF)

class LightButtonObject(ClickableObject):
    def __init__(self, pos, color, light_target, size=(0.2, 0.2)):
        self.node = vizshape.addQuad(size=size, pos=pos)
        self.node.collideMesh()
        
        self.node.color(color)
        
        self.node.disable(viz.LIGHTING)
        
        self.color = color
        self.light_target = light_target
        
    def click(self):
        self.light_target.color(self.color)
        print(f"Światło zmienione na: {self.color}")