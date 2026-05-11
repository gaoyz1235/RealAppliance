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
    "Door":"part_03",
    "Power Button":"part_04",
    "Programs Button":"part_00",
    "Timer Button":"part_01",
    "Start/Pause Button":"part_06"
}

class model_status(mu.ScreenController,mu.MagnificentController):

    timer = 0
    min = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "0"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.appliance_status['power'] = 0
        self.appliance_status['process'] = 0
        self.appliance_status['program'] = 0
        self.update_screen()
        
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.program_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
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
                if self.min == 1:
                    self.appliance_status["process"] = 0 
                    self.min = 0
                else :
                    self.min = self.min-1
                self.number_str = str(self.min)
                self.update_screen()

        self.magnificent_close(gt_parts["Door"])

        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        program_value = self.program_sensor.get_current_frame()
        if program_value['in_contact'] == True or button_contact[gt_parts['Programs Button']]:
            self.appliance_status["program"] = (self.appliance_status["program"]+1)%5
            if self.appliance_status["program"] == 1:
                self.min = 150
                self.number_str = str(self.min)
                self.update_screen()
            elif self.appliance_status["program"] == 2:
                self.min = 30
                self.number_str = str(self.min)
                self.update_screen()
            elif self.appliance_status["program"] == 3:
                self.min = 30
                self.number_str = str(self.min)
                self.update_screen()
            elif self.appliance_status["program"] == 4:
                self.min = 90
                self.number_str = str(self.min)
                self.update_screen()
        
        time_value = self.time_sensor.get_current_frame()
        if time_value['in_contact'] == True or button_contact[gt_parts['Timer Button']]:
            if self.min <= 180:
                self.min = self.min+20
                self.number_str = str(self.min)
                self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Start/Pause Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Programs Button']:
            return (gt_times-times)%5 == 0
        else:
            return gt_times == times