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
    "Lid":"part_09",
    "0 Button":"part_00",
    "LO Button":"part_03",
    "HI Button":"part_02",
    "1/6 Button":"part_01",
    "2/7 Button":"part_05",
    "3/8 Button":"part_04",
    "4/9 Button":"part_07",
    "5/10 Button":"part_06"
}

class model_status(mu.BlenderController):

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)

    def auto_check(self,button_contact):
        self.blender_button(gt_parts["0 Button"],[
            gt_parts["1/6 Button"],gt_parts["2/7 Button"],gt_parts["3/8 Button"],gt_parts["4/9 Button"],gt_parts["5/10 Button"]
        ])

    def evaluation(self,part,gt_times,times):
        return gt_times == times