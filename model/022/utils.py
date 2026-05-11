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
    "Coffeemaker Cup":"part_06",
    "Ready Tone Button":"part_03",
    "Hour Button":"part_11",
    "Carafe Temperature Button":"part_09",
    "Clean Button":"part_07",
    "Bold Flavor Strength Button":"part_08",
    "Brew/On & Auto Off Button":"part_01",
    "Prog/Auto On Button":"part_02",
    "1-4 Cup Button":"part_04",
    "Minute Button":"part_00"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    timer = 0
    appliance_status = {
        "cup":0,
        "bold":0,
        "tone":0,
        "temp":0,
        "clean":0,
        "process":0
    }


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
        self.appliance_status['tone'] = 0
        self.appliance_status['clean'] = 0
        self.appliance_status['temp'] = 0
        self.appliance_status['bold'] = 0
        self.appliance_status['cup'] = 0
    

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

        if self.get_button_status(gt_parts['1-4 Cup Button']):
            self.appliance_status["cup"] = (self.appliance_status["cup"]+1)%4
        if self.get_button_status(gt_parts['Bold Flavor Strength Button']):
            self.appliance_status["bold"] = (self.appliance_status["bold"]+1)%2
        if self.get_button_status(gt_parts['Carafe Temperature Button']):
            self.appliance_status["temp"] = (self.appliance_status["temp"]+1)%3
        if self.get_button_status(gt_parts['Ready Tone Button']):
            self.appliance_status["tone"] = (self.appliance_status["tone"]+1)%2
        if self.get_button_status(gt_parts['Clean Button']):
            self.appliance_status["clean"] = (self.appliance_status["clean"]+1)%2

        if self.get_button_status(gt_parts['Brew/On & Auto Off Button']):
            if self.button_cache[2] == 0:
                self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
            self.button_cache[2] = 1
        else:
            self.button_cache[2] = 0

        if self.get_button_status(gt_parts['Hour Button']):
            if self.button_cache[0] == 0:
                self.hour = self.hour+1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            self.button_cache[0] = 1
        else:
            self.button_cache[0] = 0
        if self.get_button_status(gt_parts['Minute Button']):
            if self.button_cache[1] == 0:
                self.min = self.min+1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            self.button_cache[1] = 1
        else:
            self.button_cache[1] = 0

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['1-4 Cup Button']:
            return (gt_times-times)%4 == 0
        if part == gt_parts['Carafe Temperature Button']:
            return (gt_times-times)%3 == 0
        if part == gt_parts['Bold Flavor Strength Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Brew/On & Auto Off Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Clean Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Ready Tone Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times