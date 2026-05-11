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
    "Oven Door":"part_00",
    "Function Dial":"part_01",
    "Temperature/DARKNESS Button":"part_05",
    "TIME/SLICES Button":"part_08",
    "Temperature conversion Button":"part_10",
    "Frozen foods Button":"part_06",
    "Start/Cancel Button":"part_07",
    "Up Button":"part_11",
    "Down Button":"part_09"
}

class model_status(mu.ScreenController,mu.LightController):
    hour = 0
    min = 0
    timer = 0
    temp = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color = (155,155,155)
        self.number_str = "000"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.appliance_status['frozen'] = 0
        self.appliance_status['setting'] = 'time'
        self.update_screen()

        self.up_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.down_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.frozen_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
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

        temp_value = self.temp_sensor.get_current_frame()
        if temp_value['in_contact'] == True or button_contact[gt_parts['Temperature/DARKNESS Button']]:
            self.appliance_status['setting'] = "temp"
        time_value = self.time_sensor.get_current_frame()
        if time_value['in_contact'] == True or button_contact[gt_parts['TIME/SLICES Button']]:
            self.appliance_status['setting'] = "time"
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Cancel Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2

        self.inner_light()

        frozen_value = self.frozen_sensor.get_current_frame()
        if frozen_value['in_contact'] == True or button_contact[gt_parts['Frozen foods Button']]:
            self.appliance_status["frozen"] = (self.appliance_status["frozen"]+1)%2

        up_value = self.up_sensor.get_current_frame()
        if up_value['in_contact'] == True or button_contact[gt_parts['Up Button']]:
            if self.appliance_status["setting"] == "time":
                self.min = self.min+5
                if self.min >= 60:
                    self.hour = self.hour+1
                    self.min = self.min-60
                self.number_str = str(self.hour).zfill(1) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.temp = self.temp+5
                self.number_str = str(self.temp)
                self.update_screen()
        down_value = self.down_sensor.get_current_frame()
        if down_value['in_contact'] == True or button_contact[gt_parts['Down Button']]:
            if self.appliance_status["setting"] == "time":
                self.min = self.min-5
                if self.min < 0:
                    self.hour = self.hour-1
                    self.min = self.min+60
                self.number_str = str(self.hour).zfill(1) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.temp = self.temp-5
                self.number_str = str(self.temp)
                self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Start/Cancel Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Frozen foods Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times