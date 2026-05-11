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
    "Door":"part_00",
    "Power Button":"part_08",
    "Express Button":"part_09",
    "Defrost Button":"part_03",
    "Pre-set/Clock Button":"part_04",
    "Start Button":"part_05",
    "Auto Cooking/Time Weight Knob":"part_02",
    "Pause/Cancel Button":"part_06",
    "Plate":"part_10"
}

class model_status(mu.ScreenController,mu.LightController,mu.MotorController):

    hour = 0
    min = 0
    timer = 0
    time_degree = 0
    appliance_status = {
        "defrost":0,
        "fast":0,
        "process":0,
        "power":0
    }



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "00:00"

        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['defrost'] = 0
        self.appliance_status['fast'] = 0
        self.appliance_status['process'] = 0
        self.appliance_status['power'] = 0
        self.update_screen()
        self.time_degree = self.get_joint_status(gt_parts['Auto Cooking/Time Weight Knob'])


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

        if abs(self.get_joint_status(gt_parts['Auto Cooking/Time Weight Knob'])-self.time_degree) > 0.17453293:
            self.time_degree = self.get_joint_status(gt_parts['Auto Cooking/Time Weight Knob'])
            self.min += 1
            self.hour += int(self.min/60)
            self.min = self.min%60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

        if self.get_button_status(gt_parts['Defrost Button']):
            self.appliance_status["defrost"] = (self.appliance_status["defrost"]+1)%2
        if self.get_button_status(gt_parts['Express Button']):
            self.appliance_status["fast"] = (self.appliance_status["fast"]+1)%4
        if self.get_button_status(gt_parts['Power Button']):
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%5
        if self.get_button_status(gt_parts['Start Button']):
            self.appliance_status["process"] = 1
        if self.get_button_status(gt_parts['Pause/Cancel Button']):
            self.appliance_status["process"] = 0

        self.inner_light()
        self.motor_plate(gt_parts["Plate"])

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Defrost Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Express Button']:
            return (gt_times-times)%4 == 0
        if part == gt_parts['Power Button']:
            return (gt_times-times)%5 == 0
        else:
            return gt_times == times