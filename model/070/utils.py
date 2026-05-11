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
    "Hour Button":"part_05",
    "Minute Button":"part_01",
    "Colar Button":"part_06",
    "Strong Button":"part_00",
    "Power Button":"part_03"
}

class model_status(mu.ScreenController):

    hour = 12
    min = 0
    colar_hour = 12
    colar_min = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)   
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "12:00"

        self.button_cache = np.zeros(4)
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['power'] = 0
        self.appliance_status['strong'] = 0
        self.appliance_status['colar'] = 0
        self.update_screen()
    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts['Power Button']):
            if self.button_cache[0] == 0:
                self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
            self.button_cache[0] = 1
        else:
            self.button_cache[0] = 0
        if self.get_button_status(gt_parts['Strong Button']):
            self.appliance_status["strong"] = (self.appliance_status["strong"]+1)%2
        if self.get_button_status(gt_parts['Colar Button']):
            if self.button_cache[1] == 0:
                self.appliance_status["colar"] = (self.appliance_status["colar"]+1)%2
                self.number_str =  self.number_str = str(self.colar_hour).zfill(2) + ":" + str(self.colar_min).zfill(2)
                self.update_screen()
            self.button_cache[1] = 1
        else:
            self.button_cache[1] = 0

        if self.get_button_status(gt_parts['Hour Button']):
            if self.button_cache[2] == 0:
                if self.appliance_status["colar"] == 1:
                    self.colar_hour = self.colar_hour+1 
                    self.number_str =  self.number_str = str(self.colar_hour).zfill(2) + ":" + str(self.colar_min).zfill(2)
                    self.update_screen()
                else:
                    self.hour = self.hour+1 
                    self.number_str =  self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                    self.update_screen()
            self.button_cache[2] = 1
        else:
            self.button_cache[2] = 0
        if self.get_button_status(gt_parts['Minute Button']):
            if self.button_cache[3] == 0:
                if self.appliance_status["colar"] == 1:
                    self.colar_min = self.colar_min+1 
                    self.number_str =  self.number_str = str(self.colar_hour).zfill(2) + ":" + str(self.colar_min).zfill(2)
                    self.update_screen()
                else:
                    self.min = self.min+1 
                    self.number_str =  self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                    self.update_screen()
            self.button_cache[3] = 1
        else:
            self.button_cache[3] = 0

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Colar Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Strong Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times