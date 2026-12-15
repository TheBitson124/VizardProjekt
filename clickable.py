import math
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
        self.image = viz.addTexture(image_path)
        img_w, img_h = self.image.getSize()[:2]
        if img_w <= 0 or img_h <= 0:
            raise ValueError("Nie można odczytać rozmiaru obrazu: %s" % image_path)
        image_ratio = float(img_w) / img_h

        temp_node = viz.addChild(model_path)
        bbox = temp_node.getBoundingBox(viz.REL_LOCAL)
        size = [bbox.width, bbox.height, bbox.depth]
        center = list(bbox.center)
        temp_node.remove()

        print("MODEL:", model_path, "WIDTH:", size[0], "HEIGHT:", size[1], "DEPTH:", size[2])

        normal = size.index(min(size))
        plane_axes = [i for i in range(3) if i != normal]

        v_axis = 1 if 1 in plane_axes else 2
        h_axis = plane_axes[0] if plane_axes[1] == v_axis else plane_axes[1]

        model_ratio = size[h_axis] / size[v_axis]

        scale = [1.0, 1.0, 1.0]
        if image_ratio > model_ratio:
            scale[h_axis] = 1.0
            scale[v_axis] = model_ratio / image_ratio
        else:
            scale[v_axis] = 1.0
            scale[h_axis] = image_ratio / model_ratio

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

        if flip_texture:
            mat = viz.Matrix()
            mat.postTrans(-0.5, -0.5, 0)
            mat.postEuler(0, 0, 180)
            mat.postTrans(0.5, 0.5, 0)
            self.node.texmat(mat)
            
    def click(self):
        if self.audio:
            self.audio.stop()
            self.audio.play()
            print("Obraz kliknięty - muzyka gra")
        else:
            print("Obraz kliknięty - brak przypisanego dźwięku")
class PictureFrameTemplate:

    def __init__(self, scene, name, opening_size=(1.186, 1.69), opening_offset=(0.0155, -0.0075),
                 texture_path=None, overlap=0.93):
        self.node = scene.getChild(name)
        box = self.node.getBoundingBox(viz.ABS_GLOBAL)
        self.center = list(box.center)
        self.center[1] += opening_offset[0]
        self.center[2] += opening_offset[1]
        self.opening = opening_size
        self.overlap = overlap
        self.texture = viz.addTexture(texture_path) if texture_path else None
        if self.texture:
            self.texture.wrap(viz.WRAP_S, viz.REPEAT)
            self.texture.wrap(viz.WRAP_T, viz.REPEAT)
        self.node.visible(viz.OFF)

    def attach(self, picture, room_center, offset=-0.005, extra_yaw=180):
        box = picture.node.getBoundingBox(viz.ABS_GLOBAL)
        size, center = list(box.size), list(box.center)
        normal = size.index(min(size))
        h_axis = 2 if normal == 0 else 0

        sign = 1 if room_center[normal] > center[normal] else -1
        if normal == 0:
            yaw = 0 if sign > 0 else 180
        else:
            yaw = -90 if sign > 0 else 90
        yaw += extra_yaw

        sy = size[1] * self.overlap / self.opening[0]
        sz = size[h_axis] * self.overlap / self.opening[1]
        scale = [1.0, sy, sz]

        lx, ly, lz = (self.center[i] * scale[i] for i in range(3))
        a = math.radians(yaw)
        wx = lx * math.cos(a) + lz * math.sin(a)
        wz = -lx * math.sin(a) + lz * math.cos(a)
        target = list(center)
        target[normal] += sign * offset

        frame = self.node.clone()
        frame.visible(viz.ON)
        frame.setScale(scale)
        frame.setEuler([yaw, 0, 0])
        frame.setPosition([target[0] - wx, target[1] - ly, target[2] - wz])
        if self.texture:
            frame.texture(self.texture)
        frame.disable(viz.LIGHTING)
        picture.frame = frame
        return frame

class SculptureObject(ClickableObject):
    def __init__(self, model_path, scene, slot, yaw=0):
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
        
        
        
        
        
class PiazzaEnvironmentController:
    """Zarządza zmianą nieba na scenie Piazza bez psucia oświetlenia budynków."""
    def __init__(self, sky_light, initial_sky_node=None, street_lights=None):
        self.sky_light = sky_light
        self.current_sky = initial_sky_node
        self.street_lights = street_lights or []

        self.presets = {
            'day': {
                'sky_file': 'sky_day.osgb',
                'light_color': viz.WHITE,
                'light_ambient': [0.8] * 3,
                'light_euler': (0, 20, 0),
                'street_lights_on': False
            },
            'night': {
                'sky_file': 'sky_night.osgb',
                'light_color': [0.3, 0.35, 0.5],
                'light_ambient': [0.35, 0.38, 0.45],
                'light_euler': (-30, 40, 0),
                'street_lights_on': True
            }
        }

    def set_time_of_day(self, mode):
        if mode not in self.presets:
            return

        cfg = self.presets[mode]

        # 1. Podmiana nieba
        if self.current_sky and self.current_sky.valid():
            self.current_sky.remove()
        self.current_sky = viz.add(cfg['sky_file'])

        # 2. Zmiana światła kierunkowego
        self.sky_light.color(cfg['light_color'])
        self.sky_light.ambient(cfg['light_ambient'])
        self.sky_light.setEuler(cfg['light_euler'])

        # 3. Włączenie / wyłączenie latarni
        for light in self.street_lights:
            if cfg['street_lights_on']:
                light.enable()
            else:
                light.disable()


class TimeOfDayButtonObject:
    """Interaktywny przycisk na panelu, zgodny z interaction_strategies.py."""
    def __init__(self, pos, button_color, mode, env_controller, label_text=''):
        self.mode = mode
        self.env_controller = env_controller

        self.node = vizshape.addBox(size=[0.16, 0.16, 0.04], pos=pos)
        self.node.color(button_color)

        if label_text:
            label = viz.addText3D(label_text, parent=self.node, fontSize=0.04)
            label.alignment(viz.ALIGN_CENTER_BOTTOM)
            label.setPosition([0, 0.1, -0.021])
            label.color(viz.WHITE)

    def is_part(self, hit_node):
        return hit_node == self.node or hit_node in self.node.getChildren()

    def click(self):
        viz.playSound('sounds/beep.wav')
        self.env_controller.set_time_of_day(self.mode)
        
        
        
class VegetationActionButtonObject:
    """Przycisk sterujący widocznością wybranych grup roślinności (dodawanie lub czyszczenie)."""
    def __init__(self, pos, button_color, target_groups, visible_state, label_text=''):
        # target_groups to lista grup (np. [trees_group] albo [trees_group, flowers_group])
        self.target_groups = target_groups
        self.visible_state = visible_state

        self.node = vizshape.addBox(size=[0.16, 0.16, 0.04], pos=pos)
        self.node.color(button_color)

        if label_text:
            label = viz.addText3D(label_text, parent=self.node, fontSize=0.032)
            label.alignment(viz.ALIGN_CENTER_BOTTOM)
            label.setPosition([0, 0.1, -0.021])
            label.color(viz.WHITE)

    def is_part(self, hit_node):
        return hit_node == self.node or hit_node in self.node.getChildren()

    def click(self):
        viz.playSound('sounds/beep.wav')
        for group in self.target_groups:
            group.visible(self.visible_state)