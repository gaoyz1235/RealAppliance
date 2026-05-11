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
    "Time Setting Lever":"part_07",
    "ON/OFF Button":"part_01",
    "Aroma Button":"part_02",
    "4-Cup Button":"part_05",
    "Autostart Button":"part_06"
}

class model_status(mu.ScreenController):

    hour = 0
    min = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.button_cache = np.zeros(2)
        self.screen_status.bg_color= (100,100,100)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.mark = {}
        self.mark_bool = {}
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        

        self.appliance_status['power'] = 0
        self.appliance_status['aroma'] = 0
        self.appliance_status['4cup'] = 0
        self.update_screen()
    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts['ON/OFF Button']):
            if self.button_cache[0] == 0:
                self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
            self.button_cache[0] = 1
        else:
            self.button_cache[0] = 0
        if self.get_button_status(gt_parts['Aroma Button']):
            if self.button_cache[1] == 0:
                self.appliance_status["aroma"] = (self.appliance_status["aroma"]+1)%2
                self.mark_bool["Aroma"] = not self.mark_bool["Aroma"]
                self.update_screen()
            self.button_cache[1] = 1
        else:
            self.button_cache[1] = 0
        if self.get_button_status(gt_parts['4-Cup Button']):
            self.appliance_status["4cup"] = (self.appliance_status["4cup"]+1)%2

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['ON/OFF Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Aroma Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['4-Cup Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times