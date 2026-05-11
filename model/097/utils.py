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
    "Lever":"part_01",
    "Browning Control Knob":"part_03",
    "Frost Button":"part_02",
    "Pop Button":"part_00"
}

class model_status(mu.InnerSpringController):
    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)      
        self.appliance_status["mode"] = "none"

    def auto_check(self,button_contact):
        self.pop_lever_with_button(gt_parts['Lever'],gt_parts['Pop Button'])

        if self.get_button_status(gt_parts['Frost Button']):
            if self.appliance_status["mode"] == "defrost":
                self.appliance_status["mode"] = "none"
            else:
                self.appliance_status["mode"] = "defrost"

    def evaluation(self,part,gt_times,times):
        return gt_times == times