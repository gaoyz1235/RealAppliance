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
    "Cancel Button":"part_00",
    "Extra-Lift Carriage Control Lever":"part_01",
    "Bagel/Muffin Button":"part_04",
    "Defrost Button":"part_02",
    "Reheat Button":"part_05",
    "Browning Control Knob":"part_03"
}

class model_status(mu.InnerSpringController):


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['bagel'] = 0
        self.appliance_status['mode'] = "none"

    def auto_check(self,button_contact):
        self.pop_lever_with_button(gt_parts["Extra-Lift Carriage Control Lever"],gt_parts["Cancel Button"])

        if self.get_button_status(gt_parts['Defrost Button']):
            if self.appliance_status["mode"] == "defrost":
                self.appliance_status["mode"] = "none"
            elif self.appliance_status["mode"] == "reheat":
                self.appliance_status["mode"] = "d+r"
            else:
                self.appliance_status["mode"] = "defrost"
        if self.get_button_status(gt_parts['Reheat Button']):
            if self.appliance_status["mode"] == "defrost":
                self.appliance_status["mode"] = "d+r"
            elif self.appliance_status["mode"] == "reheat":
                self.appliance_status["mode"] = "none"
            else:
                self.appliance_status["mode"] = "reheat"
        if self.get_button_status(gt_parts["Bagel/Muffin Button"]):
            self.appliance_status["bagel"] = (self.appliance_status["bagel"]+1)%2

    def evaluation(self,part,gt_times,times):
        return gt_times == times