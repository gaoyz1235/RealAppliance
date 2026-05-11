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
    "Top Lid":"part_02",
    "Program Button":"part_01",
    "Water Level Button":"part_05",
    "Extra Rinse Button":"part_06",
    "Start/Pause Button":"part_00",
    "On/Off Button":"part_03"
}

class model_status(mu.ScreenController):

    min = 0
    sec = 0
    timer = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']

        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "00:00"
        

        self.appliance_status["menu"] = 0
        self.appliance_status["power"] = 0
        self.appliance_status["level"] = 0
        self.appliance_status["process"] = 0
        self.appliance_status["rinse"] = 0
        self.update_screen()
        self.level_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.rinse_sensor = ContactSensor(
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
            if self.timer == 60:
                self.timer = 0
                if self.min == 0 and self.sec == 1:
                    self.appliance_status["process"] = 0 
                    self.sec = 0
                elif self.sec == 0:
                    self.min = self.min-1
                    self.sec = 59
                else :
                    self.sec = self.sec-1
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
        
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['On/Off Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        rinse_value = self.rinse_sensor.get_current_frame()
        if rinse_value['in_contact'] == True or button_contact[gt_parts['Extra Rinse Button']]:
            self.appliance_status["rinse"] = (self.appliance_status["rinse"]+1)%2
        menu_value = self.menu_sensor.get_current_frame()
        if menu_value['in_contact'] == True or button_contact[gt_parts['Program Button']]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%8
            if self.appliance_status["menu"] == 1:
                self.min = 75
                self.sec = 0
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
            elif self.appliance_status["menu"] == 2:
                self.min = 22
                self.sec = 0
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
            elif self.appliance_status["menu"] == 3:
                self.min = 6
                self.sec = 30
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
            elif self.appliance_status["menu"] == 4:
                self.min = 100
                self.sec = 0
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
            elif self.appliance_status["menu"] == 5:
                self.min = 65
                self.sec = 0
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
            elif self.appliance_status["menu"] == 6:
                self.min = 52
                self.sec = 0
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()
            elif self.appliance_status["menu"] == 6:
                self.min = 4
                self.sec = 0
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.update_screen()

        level_value = self.level_sensor.get_current_frame()
        if level_value['in_contact'] == True or button_contact[gt_parts['Water Level Button']]:
            self.appliance_status["level"] = (self.appliance_status["level"]+1)%5

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Extra Rinse Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['On/Off Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Start/Pause Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Program Button']:
            return (gt_times-times)%8 == 0
        if part == gt_parts['Water Level Button']:
            return (gt_times-times)%5 == 0
        else:
            return gt_times == times