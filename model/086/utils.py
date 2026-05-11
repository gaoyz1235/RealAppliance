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
    "Lid":"part_05",
    "On/Off Switch":"part_02",
    "High/Variable Switch":"part_03",
    "Variable Speed Dial":"part_04"
}
class model_status(mu.BasicController):
    
    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['power'] = 0
        self.appliance_status['setting'] = 0

    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts['On/Off Switch']):
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        if self.get_button_status(gt_parts['High/Variable Switch']):
            self.appliance_status["setting"] = (self.appliance_status["setting"]+1)%2

    def evaluation(self,part,gt_times,times):
        return gt_times == times