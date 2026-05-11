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
    "Power Button":"part_02",
    "Single Coffee Button":"part_01",
    "Double Coffee Button":"part_03",
    "Steam Button":"part_05",
    "Steam Knob":"part_00"
}

class model_status(mu.ScreenController):

    temp = 0



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.number_str = "0C"
        self.screen_status = bg_color= (0,0,0)

        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status["steam"] = 0
        self.appliance_status["power"] = 0
        self.appliance_status["mode"] = "none"
        self.update_screen()
    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts["Power Button"]):
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        if self.get_button_status(gt_parts["Single Coffee Button"]):
            if self.appliance_status["mode"] == "single":
                self.appliance_status["mode"] = "none"
            else:
                self.appliance_status["mode"] = "single"
        if self.get_button_status(gt_parts["Double Coffee Button"]):
            if self.appliance_status["mode"] == "double":
                self.appliance_status["mode"] = "none"
            else:
                self.appliance_status["mode"] = "double"
        if self.get_button_status(gt_parts["Steam Button"]):
            self.appliance_status["steam"] = (self.appliance_status["steam"]+1)%2

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Steam Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times