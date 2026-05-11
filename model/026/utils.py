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
    "Coffee Amount Knob":"part_01",
    "1 Cup and 2 Cup Button":"part_02",
    "Confirm Button":"part_03",
    "Coffee Temperature Button":"part_05",
    "Function Knob":"part_08",
    "Steam Button":"part_06"
}

class model_status(mu.BasicController):


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['cup'] = 0
        self.appliance_status['steam'] = 0
        self.appliance_status['temp'] = 0
        self.appliance_status['process'] = 0
    

    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts['1 Cup and 2 Cup Button']):
            self.appliance_status['cup'] = (self.appliance_status['cup']+1)%2
        if self.get_button_status(gt_parts['Coffee Temperature Button']):
            self.appliance_status['temp'] = (self.appliance_status['temp']+1)%3
        if self.get_button_status(gt_parts['Confirm Button']):
            self.appliance_status['process'] = (self.appliance_status['process']+1)%2
        if self.get_button_status(gt_parts['Steam Button']):
            self.appliance_status['steam'] = (self.appliance_status['steam']+1)%2


    def evaluation(self,part,gt_times,times):
        if part == gt_parts['1 Cup and 2 Cup Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Coffee Temperature Button']:
            return (gt_times-times)%3 == 0
        if part == gt_parts['Confirm Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Steam Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times