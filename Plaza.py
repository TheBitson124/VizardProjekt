import os
import viz
import vizfx
import vizshape
from clickable import (
    PiazzaEnvironmentController,
    TimeOfDayButtonObject,
    VegetationActionButtonObject
)

# 1. Ścieżki do zasobów
script_dir = os.path.dirname(os.path.abspath(__file__))
resources_path = os.path.join(script_dir, 'resources')
viz.res.addPath(resources_path)

# 2. Oryginalne oświetlenie sceny z dema Piazza
viz.MainView.getHeadLight().disable()
sky_light = viz.addDirectionalLight(euler=(0, 20, 0))
sky_light.color(viz.WHITE)
sky_light.ambient([0.8] * 3)
viz.setOption('viz.lightModel.ambient', [0] * 3)

# 3. Wczytanie głównego modelu mapy
model = vizfx.addChild('piazza.osgb')
viz.addChild('piazza_animations.osgb')

# Dźwięk fontanny w przestrzeni 3D
model.playsound('fountain.wav', viz.LOOP, node='fountain-sound')

# Usunięcie wbudowanego nieba i załadowanie początkowego nieba dziennego
skydome = model.getChild('pz_skydome')
if skydome:
    skydome.remove()
initial_sky = viz.add('sky_day.osgb')

# Postać siedząca na ławce
male = viz.addAvatar('vcc_male2.cfg', pos=(-6.5, 0, 13.5), euler=(90, 0, 0))
male.state(6)

# 4. Światła latarni ulicznych
lamp_positions = [
    [-8.5, 3.2, 10.0],
    [8.5, 3.2, 10.0],
    [-8.5, 3.2, -10.0],
    [8.5, 3.2, -10.0]
]
street_lights = []
for l_pos in lamp_positions:
    lamp = vizfx.addPointLight(pos=l_pos, color=[1.0, 0.85, 0.55])
    lamp.intensity(1.8)
    lamp.disable()
    street_lights.append(lamp)

# 5. Grupa donic z krzewami i kwiatami (domyślnie schowana na starcie)
flowers_group = viz.addGroup()

flower_spots = [
    [-3.2, 0, 3.2],    # Wokół środka / fontanny
    [3.2, 0, 3.2],
    [-3.2, 0, -3.2],
    [3.2, 0, -3.2],
    [-6.0, 0, 9.5],    # Przy budynkach / wejściach
    [6.0, 0, 9.5],
    [-6.0, 0, -9.5],
    [6.0, 0, -9.5]
]

flower_colors = [
    [0.9, 0.2, 0.25],   # Czerwone kwiaty
    [0.95, 0.75, 0.1],  # Żółte kwiaty
    [0.85, 0.3, 0.75],  # Fioletowo-różowe kwiaty
    [0.95, 0.45, 0.15]  # Pomarańczowe kwiaty
]

for idx, f_pos in enumerate(flower_spots):
    plant = viz.addChild('plant.osgb', parent=flowers_group)
    if plant.valid():
        plant.setPosition(f_pos)
        plant.setScale([1.4, 1.4, 1.4])
    else:
        plant.remove()
        pot = vizshape.addCylinder(height=0.45, radius=0.35, pos=[f_pos[0], 0.225, f_pos[2]], parent=flowers_group)
        pot.color([0.62, 0.30, 0.16])
        bush = vizshape.addSphere(radius=0.48, pos=[f_pos[0], 0.65, f_pos[2]], parent=flowers_group)
        bush.color([0.16, 0.52, 0.18])
        f_col = flower_colors[idx % len(flower_colors)]
        for dx, dz in [(-0.18, 0.15), (0.2, 0.1), (0.0, -0.22)]:
            blossom = vizshape.addSphere(
                radius=0.14,
                pos=[f_pos[0] + dx, 0.98, f_pos[2] + dz],
                parent=flowers_group
            )
            blossom.color(f_col)

flowers_group.visible(False)

# 6. Inicjalizacja kontrolera pory dnia
env_controller = PiazzaEnvironmentController(
    sky_light=sky_light,
    initial_sky_node=initial_sky,
    street_lights=street_lights
)

# 7. Budowa panelu sterowania z 4 przyciskami (Dzień, Noc, +Kwiaty, Wyczyść)
interactables = []

panel_x = 2.0
panel_y = 1.4
panel_z = 3.0

post = vizshape.addBox(size=[0.08, panel_y, 0.08], pos=[panel_x, panel_y / 2.0, panel_z + 0.04])
post.color([0.2, 0.2, 0.2])

board = vizshape.addBox(size=[1.05, 0.34, 0.03], pos=[panel_x, panel_y, panel_z + 0.02])
board.color([0.15, 0.15, 0.18])

# Przycisk 1: Dzień
btn_day = TimeOfDayButtonObject(
    pos=[panel_x - 0.36, panel_y, panel_z],
    button_color=viz.YELLOW,
    mode='day',
    env_controller=env_controller,
    label_text='DZIEN'
)
interactables.append(btn_day)

# Przycisk 2: Noc
btn_night = TimeOfDayButtonObject(
    pos=[panel_x - 0.12, panel_y, panel_z],
    button_color=[0.2, 0.35, 0.8],
    mode='night',
    env_controller=env_controller,
    label_text='NOC'
)
interactables.append(btn_night)

# Przycisk 3: Dodaj donice z krzewami i kwiatami
btn_add_flowers = VegetationActionButtonObject(
    pos=[panel_x + 0.12, panel_y, panel_z],
    button_color=[0.85, 0.35, 0.65],
    target_groups=[flowers_group],
    visible_state=True,
    label_text='+ KWIATY'
)
interactables.append(btn_add_flowers)

# Przycisk 4: Wyczyść donice
btn_clear_all = VegetationActionButtonObject(
    pos=[panel_x + 0.36, panel_y, panel_z],
    button_color=viz.RED,
    target_groups=[flowers_group],
    visible_state=False,
    label_text='WYCZYSC'
)
interactables.append(btn_clear_all)