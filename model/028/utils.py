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
    "Door":"part_04",
    "Power Level Button":"part_02",
    "Defrost Button":"part_03",
    "Pause/Cancel Button":"part_00",
    "Clock/Preset Button":"part_01",
    "Weight ADJ./ECO Button":"part_07",
    "Start/Quick Start Button":"part_06",
    "Time/Menu Knob":"part_06",
    "Plate":"part_09"
}

class model_status(mu.ScreenController,mu.MotorController,mu.LightController):
    hour = 0
    min = 0
    timer = 0
    time_degree = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color = (0,0,0)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['defrost'] = 0
        self.appliance_status['power'] = 0
        self.appliance_status['weight'] = 0
        self.update_screen()
        self.time_degree = self.get_joint_status(gt_parts['Time/Menu Knob'])

        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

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

        self.motor_plate(gt_parts["Plate"])

        if abs(self.get_joint_status(gt_parts['Time/Menu Knob'])-self.time_degree) > 0.08726646:
            self.time_degree = self.get_joint_status(gt_parts['Time/Menu Knob'])
            self.min += 1
            self.hour += int(self.min/60)
            self.min = self.min%60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

        if self.get_button_status(gt_parts['Defrost Button']):
            self.appliance_status["defrost"] = (self.appliance_status["defrost"]+1)%2
        if self.get_button_status(gt_parts['Power Level Button']):
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%6
        if self.get_button_status(gt_parts['Weight ADJ./ECO Button']):
            self.appliance_status["weight"] = (self.appliance_status["weight"]+1)%6

        if self.get_button_status(gt_parts['Pause/Cancel Button']):
            self.appliance_status["process"] = 0

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Quick Start Button']]:
            self.appliance_status["process"] = 1

        self.inner_light()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Defrost Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Power Level Button']:
            return (gt_times-times)%6 == 0
        if part == gt_parts['Weight ADJ./ECO Button']:
            return (gt_times-times)%6 == 0
        else:
            return gt_times == times