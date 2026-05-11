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
   "Steam/Hot water Knob":"part_09",
   "On/Off Button":"part_07",
   "1 Cup Coffee Button":"part_02",
   "2 Cup Coffee Button":"part_01",
   "Clean Button":"part_08",
   "Choose Knob":"part_05",
   "Steam Button":"part_03",
   "1 Cup Massive Button":"part_04",
   "2 Cup Massive Button":"part_06"
}

class model_status(mu.BasicController):

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.appliance_status['power'] = 0
        self.appliance_status['steam'] = 0
        self.appliance_status['clean'] = 0
        self.appliance_status['mode'] = "none"

    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts["On/Off Button"]):
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        if self.get_button_status(gt_parts["Steam Button"]):
            self.appliance_status["steam"] = (self.appliance_status["steam"]+1)%2
        if self.get_button_status(gt_parts["1 Cup Coffee Button"]):
            self.appliance_status["mode"] = "1_coffee"
        if self.get_button_status(gt_parts["2 Cup Coffee Button"]):
            self.appliance_status["mode"] = "2_coffee"
        if self.get_button_status(gt_parts["1 Cup Massive Button"]):
            self.appliance_status["mode"] = "1_massive"
        if self.get_button_status(gt_parts["2 Cup Massive Button"]):
            self.appliance_status["mode"] = "2_massive"

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Steam Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['On/Off Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times