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
    "Lid":"part_00",
    "Off Button":"part_04",
    "Slice/Shred Button":"part_03",
    "Puree/Mix Button":"part_06",
    "Pulse to chop Button":"part_02"
}

class model_status(mu.BlenderController):



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
    


    def auto_check(self,button_contact):
        self.blender_button(gt_parts["Off Button"],[
            gt_parts["Pulse to chop Button"],gt_parts["Puree/Mix Button"],gt_parts["Slice/Shred Button"]
        ])

    def evaluation(self,part,gt_times,times):
        return gt_times == times