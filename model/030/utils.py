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
    "Set Time Button":"part_02",
    "Delay Brew Button":"part_06",
    "Carafe Button":"part_05",
    "Cup Size Button":"part_04",
    "Brew Strength Button":"part_01",
    "Single Button":"part_03",
    "Brew Now Button":"part_00"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    timer = 0
    mark_bool={}


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= 155
        self.button_cache = np.zeros(2)
        self.screen_status.mark = {}
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        self.update_screen()

        self.number_str = "00:00"

        self.appliance_status['size'] = 0
        self.appliance_status['strength'] = 0
        self.appliance_status['mode'] = "single"
        self.appliance_status['process'] = 0
    

    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts['Cup Size Button']):
            self.appliance_status["size"] = (self.appliance_status["size"]+1)%5
        if self.get_button_status(gt_parts['Brew Strength Button']):
            if self.button_cache[0] == 0:
                self.appliance_status["strength"] = (self.appliance_status["strength"]+1)%2
                self.mark_bool["Bold"] = not self.mark_bool["Bold"]
                self.update_screen()
            self.button_cache[0] = 1
        else:
            self.button_cache[0] = 0

        if self.get_button_status(gt_parts['Carafe Button']):
            self.appliance_status["mode"] = "carafe"
        if self.get_button_status(gt_parts['Single Button']):
            if self.button_cache[1] == 0:
                self.appliance_status["mode"] = "single"
                self.mark_bool["Single"] = not self.mark_bool["Single"]
                self.update_screen()
            self.button_cache[1] = 1
        else:
            self.button_cache[1] = 0
        if self.get_button_status(gt_parts['Delay Brew Button']):
            self.appliance_status["mode"] = "delay"

        if self.get_button_status(gt_parts['Brew Now Button']):
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Brew Now Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Cup Size Button']:
            return (gt_times-times)%5 == 0
        if part == gt_parts['Brew Strength Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times