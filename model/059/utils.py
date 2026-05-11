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
    "Basket":"part_07",
    "Minus sign Button":"part_01",
    "Plus sign Button":"part_00",
    "Power Button":"part_04",
    "Start-Stop Button":"part_02",
    "Time-Temp Button":"part_03"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    temp = 60
    timer =0


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color = 0
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['setting'] = "time"
        self.appliance_status['process'] = 0
        self.appliance_status['power'] = 0
        self.update_screen()
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.setting_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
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

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start-Stop Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        power_value = self.start_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        setting_value = self.setting_sensor.get_current_frame()
        if setting_value['in_contact'] == True or button_contact[gt_parts['Time-Temp Button']]:
            if self.appliance_status["setting"] == "time":
                self.appliance_status["setting"] = "temp"
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.appliance_status["setting"] = "time"
                self.number_str = str(self.temp)
                self.update_screen()
        
        plus_value = self.plus_sensor.get_current_frame()
        if plus_value['in_contact'] == True or button_contact[gt_parts['Plus sign Button']]:
            if self.appliance_status["setting"] == "time":
                self.min = self.min+5
                if self.min >= 60:
                    self.hour = self.hour+1
                    self.min = self.min-60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.temp = self.temp+5
                self.number_str = str(self.temp)
                self.update_screen()
        minor_value = self.minor_sensor.get_current_frame()
        if minor_value['in_contact'] == True or button_contact[gt_parts['Minus sign Button']]:
            if self.appliance_status["setting"] == "time":
                self.min = self.min+5
                if self.min >= 60:
                    self.hour = self.hour+1
                    self.min = self.min-60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.temp = self.temp-5
                self.number_str = str(self.temp)
                self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Start-Stop Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times