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
    "Steam/Hot Water Knob":"part_00",
    "On/Off Button":"part_02",
    "SINGLE Filter Size Button":"part_03",
    "DOUBLE Filter Size Button":"part_04",
    "SINGLE Brew Size Button":"part_05",
    "DOUBLE Brew Size Button":"part_06",
    "PROGRAM Button":"part_01"
}

class model_status(mu.BasicController):

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
    
        self.appliance_status['brew'] = 0
        self.appliance_status['power'] = 0
        self.appliance_status['fliter'] = 0

    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts['On/Off Button']):
            self.appliance_status['power'] = (self.appliance_status['power']+1)%2
        if self.get_button_status(gt_parts['SINGLE Filter Size Button']):
            self.appliance_status['fliter'] = 1
        if self.get_button_status(gt_parts['DOUBLE Filter Size Button']):
            self.appliance_status['fliter'] = 2
        if self.get_button_status(gt_parts['SINGLE Brew Size Button']):
            self.appliance_status['brew'] = 1
        if self.get_button_status(gt_parts['DOUBLE Brew Size Button']):
            self.appliance_status['brew'] = 2


    def evaluation(self,part,gt_times,times):
        if part == gt_parts['On/Off Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times