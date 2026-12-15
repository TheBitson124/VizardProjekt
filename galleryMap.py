import os
import viz
import vizfx
from clickable import RadioObject, PictureObject, SculptureObject, PictureFrameTemplate


script_dir = os.path.dirname(os.path.abspath(__file__))
resources_path = os.path.join(script_dir, 'resources')
viz.res.addPath(resources_path)

model = vizfx.addChild('vr_gallery_house_baked/scene2.osgb')


model.getChild('Pictures_2').visible(viz.OFF)
frame_template = PictureFrameTemplate(model, 'PictureFrame',
                                      texture_path='vr_gallery_house_baked/textures/frame_wood.jpg')
ROOM_MAIN = [0.0, 1.4, 0.0]
ROOM_SMALL = [-6.5, 1.4, 4.1]
music_dir = os.path.join(resources_path, 'music')

interactables = []


audio_data = [
    ("music/radio/music_radio.mp3", 1.0),
    ("music/radio/music_radio2.mp3", 1.0)
    ]
radio = RadioObject(f'items/marshall_bluetooth_speaker/radio.osgb', pos=[0, 0, 0], audio_data=audio_data)
interactables.append(radio)


obrazy_dir = os.path.join(resources_path, 'vr_gallery_house_baked', 'Obrazy')

def find_file_with_prefix(directory, prefix, extensions):
    if not os.path.exists(directory):
        return None
    for filename in sorted(os.listdir(directory)):
        if filename.startswith(prefix) and filename.lower().endswith(extensions):
            return os.path.join(directory, filename)
    return None

MAX_OBRAZY = 20

for index in range(1, MAX_OBRAZY + 1):
    prefix = f"{index:02d}_"
    
    img_path = find_file_with_prefix(obrazy_dir, prefix, ('.png', '.jpg', '.jpeg'))
    audio_path = find_file_with_prefix(music_dir, prefix, ('.mp3', '.wav', '.ogg'))
    
    if not img_path:
        print(f"Pominieto Obraz {index} (prefiks {prefix}) - brak zdjecia.")
        continue

    model_rel_path = f'vr_gallery_house_baked/Obraz{index}.osgb'
    model_full_path = os.path.join(resources_path, 'vr_gallery_house_baked', f'Obraz{index}.osgb')
    
    if not os.path.exists(model_full_path):
        print(f"Pominieto Obraz {index} - brak pliku modelu {model_rel_path}.")
        continue
        
    position = [0, 0, 0] 
    
    try:
        picture = PictureObject(model_rel_path, pos=position, audio_path=audio_path, image_path=img_path)
        frame_template.attach(picture, ROOM_MAIN if index <= 10 else ROOM_SMALL)
        interactables.append(picture)
        audio_info = os.path.basename(audio_path) if audio_path else "BRAK (tylko obraz)"
        print(f"Zaladowano: Obraz{index}.osgb | Zdjecie: {os.path.basename(img_path)} | Audio: {audio_info}")
    except Exception as e:
        print(f"Blad podczas ladowania zestawu dla indeksu {index}: {e}")


rzezby_dir = os.path.join(resources_path, 'vr_gallery_house_baked', 'Rzezby')
MODEL_EXT = ('.osgb', '.gltf', '.glb', '.obj')

MIEJSCE_1 = ([-0.0966, 0.9633, 9.014], [1.831, 2.028, 2.065])
MYSLICIEL = os.path.join(resources_path, 'the_thinker_by_auguste_rodin', 'scene.gltf')

MIEJSCA_RZEZB = {
    'Rzezba1': (MIEJSCE_1, 0, MYSLICIEL, 296),
    'Rzezba2': ('Sculpt2', 0, None, 0),
}

def find_model(path):
    if os.path.isdir(path):
        for name in sorted(os.listdir(path)):
            found = find_model(os.path.join(path, name))
            if found:
                return found
        return None
    return path if path.lower().endswith(MODEL_EXT) else None

for folder, (slot, yaw, default_model, default_yaw) in MIEJSCA_RZEZB.items():
    folder_path = os.path.join(rzezby_dir, folder)
    os.makedirs(folder_path, exist_ok=True)
    model_path = find_model(folder_path)

    if not model_path:
        model_path, yaw = default_model, default_yaw

    if not model_path:
        continue

    try:
        sculpture = SculptureObject(model_path.replace(os.sep, '/'), model, slot, yaw)
        interactables.append(sculpture)
        print(f"Zaladowano {folder}: {model_path}")
    except Exception as e:
        print(f"Blad podczas ladowania {folder}: {e}")
