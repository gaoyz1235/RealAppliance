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
    "Lid":"part_03",
    "Off Button":"part_00",
    "Mix/Milkshake/Easyclean Button":"part_01",
    "Puree/Smoothie/Icy Drink Button":"part_02",
    "Dice/Chop/Salsa Button":"part_04",
    "Frind/Crush Ice/Grate Button":"part_06"
}

class model_status(mu.BlenderController):

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
    

    def auto_check(self,button_contact):
        self.blender_button(gt_parts["Off Button"],[
                gt_parts["Dice/Chop/Salsa Button"],gt_parts['Frind/Crush Ice/Grate Button'],gt_parts['Mix/Milkshake/Easyclean Button'],gt_parts['Puree/Smoothie/Icy Drink Button']
            ])


    def evaluation(self,part,gt_times,times):
        return gt_times == times