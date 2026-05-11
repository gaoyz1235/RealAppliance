import omni
from PIL import Image ,ImageDraw, ImageFont
import imageio
import numpy as np
import json
from pxr import UsdLux
from isaacsim.core.prims import Articulation
from isaacsim.storage.native import get_assets_root_path
from isaacsim.core.api.materials import OmniPBR
from omni.isaac.sensor import ContactSensor
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mech_utils_class as mu

gt_parts={
    "wash timer": "part_01",
    "cycle selector": "part_02",
    "spin dry timer": "part_00",
    "spin dryer lid": "part_04",
    "wash tub lid": "part_05"
}

class model_status(mu.BasicController):
    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        
    def auto_check(self,button_contact):
        return

    def evaluation(self,part,gt_times,times):
        return gt_times == times