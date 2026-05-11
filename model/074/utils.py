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
    "Lid":"part_06",
    "Pulse/OFF Button":"part_05",
    "HI/LO Button":"part_04",
    "Puree/Clean Button":"part_00",
    "Chop/Mix Button":"part_01",
    "Smoothie/Blend Button":"part_02",
    "Ice Crush/Beat Button":"part_03"
}

class model_status(mu.BlenderController):

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)

    def auto_check(self,button_contact):
        self.blender_button(gt_parts["Pulse/OFF Button"],[
            gt_parts["Chop/Mix Button"],gt_parts["Ice Crush/Beat Button"],gt_parts["Puree/Clean Button"],gt_parts["Smoothie/Blend Button"]
        ])

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['HI/LO Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Pulse/OFF Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times