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
    "Lid":"part_00",
    "PROG Button":"part_04",
    "COLOUR Button":"part_05",
    "SIZE Button":"part_02",
    "START/STOP Button":"part_03",
    "- Button":"part_06",
    "+ Button":"part_07"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    timer = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.button_cache = np.zeros(3)
        self.screen_status = bg_color= (0,0,0)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['process'] = 0
        self.appliance_status['program'] = 0
        self.appliance_status['color'] = 0
        self.appliance_status['size'] = 0

    def auto_check(self,button_contact):
        if self.appliance_status["process"] == 1:
            self.timer =  self.timer+1
            if self.timer == 3600:
                self.timer = 0
                if self.hour == 0 and self.min == 1:
                    self.appliance_status["process"] = 0 
                    self.min = 0
                elif self.min == 0:
                    self.hour = self.hour-1
                    self.min = 59
                else :
                    self.min = self.min-1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        if self.get_button_status(gt_parts['PROG Button']):
            self.appliance_status["program"] = (self.appliance_status["program"]+1)%13
        if self.get_button_status(gt_parts['SIZE Button']):
            self.appliance_status["size"] = (self.appliance_status["size"]+1)%4
        if self.get_button_status(gt_parts['COLOUR Button']):
            self.appliance_status["color"] = (self.appliance_status["color"]+1)%4
        if self.get_button_status(gt_parts['START/STOP Button']):
            if self.button_cache[0] == 0:
                self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
            self.button_cache[0] = 1
        else:
            self.button_cache[0] = 0
        if self.get_button_status(gt_parts['+ Button']):
            if self.button_cache[1] == 0:
                if self.hour < 13:
                    self.min = self.min+10
                    if self.min > 60:
                        self.hour = self.hour+1
                        self.min = self.min-60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            self.button_cache[1] = 1
        else:
            self.button_cache[1] = 0
        if self.get_button_status(gt_parts['- Button']):
            if self.button_cache[2] == 0:
                if self.hour > 0 or self.min > 10:
                    self.min = self.min-10
                    if self.min < 0:
                        self.hour = self.hour-1
                        self.min = self.min+60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            self.button_cache[2] = 1
        else:
            self.button_cache[2] = 0

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['PROG Button']:
            return (gt_times-times)%13 == 0
        if part == gt_parts['SIZE Button']:
            return (gt_times-times)%4 == 0
        if part == gt_parts['COLOUR Button']:
            return (gt_times-times)%4 == 0
        if part == gt_parts['START/STOP Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times