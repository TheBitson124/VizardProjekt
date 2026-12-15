import viz
import vizconnect

# 1. Uruchomienie Vizard i VR z Twojego pliku konfiguracyjnego
# (zastępuje standardowe viz.go() oraz ręczne dodawanie gogli/kontrolerów)
vizconnect.go('Config/vizConfig.py')

# Włączenie poruszania się gałkami (zgodnie z Twoją konfiguracją transportu)
transport = vizconnect.getTransport('wandmagiccarpet')
if transport:
  transport.setEnabled(True)

# Opcjonalnie: ustawienie pozycji startowej gracza na środku placu
# (w vizconnect przesuwamy węzeł transportu, a nie bezpośrednio MainView)
transport_node = vizconnect.getTransport('wandmagiccarpet').getNode3d()
transport_node.setPosition([0, 0, 0])

# 2. Konfiguracja oświetlenia sceny
viz.setMultiSample(4)
viz.MainView.getHeadLight().disable()
sky_light = viz.addDirectionalLight(euler=(0, 20, 0))
sky_light.color(viz.WHITE)
sky_light.ambient([0.8] * 3)
viz.setOption('viz.lightModel.ambient', [0] * 3)

# 3. Wczytanie otoczenia Piazza
piazza = viz.addChild('piazza.osgb')
viz.addChild('piazza_animations.osgb')

# Dźwięk fontanny w przestrzeni 3D
piazza.playsound('fountain.wav', viz.LOOP, node='fountain-sound')

# Podmiana statycznego nieba na animowane
piazza.getChild('pz_skydome').remove()
day = viz.add('sky_day.osgb')

# Postać siedząca na ławce (możesz usunąć, jeśli plac ma być pusty)
male = viz.addAvatar('vcc_male2.cfg', pos=(-6.5, 0, 13.5), euler=(90, 0, 0))
male.state(6)
