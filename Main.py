import os
import viz
import vizcam
import vizact
import vizconnect

import pip
import sys, site, importlib
try:
    import PIL
except ImportError:
    from pip._internal.cli.main import main as pip_main
    code = pip_main(['install', 'Pillow', '--user'])
    print('pip exit code:', code)  # 0 = OK

    # Make Vizard's Python look in the user site-packages folder
    user_site = site.getusersitepackages()
    if user_site not in sys.path:
        sys.path.append(user_site)
    importlib.invalidate_caches()
    import PIL
    
import galleryMap
from interaction_strategies import VRInteractionStrategy,DesktopInteractionStrategy



script_dir = os.path.dirname(os.path.abspath(__file__))

map = galleryMap
strategy = DesktopInteractionStrategy(map)
viz.go()

#try:
#    strategy = VRInteractionStrategy(map)
#except:
#    print("No VR connected, switching to PC")
#    strategy = DesktopInteractionStrategy(galleryMap)
