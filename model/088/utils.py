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
    "Oven Door":"part_05",
    "Power Button":"part_01",
    "Mode + Button":"part_11",
    "Mode - Button":"part_03",
    "Temp + Button":"part_10",
    "Temp - Button":"part_00",
    "Time + Button":"part_09",
    "Time - Button":"part_02",
    "Start/Stop Button":"part_06",
    "Light Button":"part_08"
}

class model_status(mu.ScreenController,mu.LightController,mu.MagnificentController):
    hour = 0
    min = 15
    temp = 100
    timer = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color = (0,0,0)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['power'] = 0
        self.appliance_status['menu'] = 0
        self.update_screen()
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.light_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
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

        self.magnificent_close(gt_parts["Oven Door"])

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Stop Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
            self.update_screen()
        
        time_plus_value = self.time_plus_sensor.get_current_frame()
        if time_plus_value['in_contact'] == True or button_contact[gt_parts['Time + Button']]:
            self.min = self.min+1
            if self.min > 60:
                self.hour = self.hour+1
                self.min = self.min-60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()
        time_minor_value = self.time_minor_sensor.get_current_frame()
        if time_minor_value['in_contact'] == True or button_contact[gt_parts['Time - Button']]:
            self.min = self.min-1
            if self.min < 0:
                self.hour = self.hour-1
                self.min = self.min+60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

        temp_plus_value = self.temp_plus_sensor.get_current_frame()
        if temp_plus_value['in_contact'] == True or button_contact[gt_parts['Temp + Button']]:
            self.temp = self.temp+25
            self.number_str = str(self.temp)
            self.update_screen()
        temp_minor_value = self.temp_minor_sensor.get_current_frame()
        if temp_minor_value['in_contact'] == True or button_contact[gt_parts['Temp - Button']]:
            self.temp = self.temp-25
            self.number_str = str(self.temp)
            self.update_screen()

        menu_plus_value = self.menu_plus_sensor.get_current_frame()
        if menu_plus_value['in_contact'] == True or button_contact[gt_parts['Mode + Button']]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%9
        menu_minor_value = self.menu_minor_sensor.get_current_frame()
        if menu_minor_value['in_contact'] == True or button_contact[gt_parts['Mode - Button']]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]-1)%9

        light_value = self.light_sensor.get_current_frame()
        if light_value['in_contact'] == True or button_contact[gt_parts['Light Button']]:
            self.appliance_status["light"] = (self.appliance_status["light"]+1)%2
        self.control_light()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Start/Stop Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Mode + Button']:
            return (gt_times-times)%9 == 0
        if part == gt_parts['Mode - Button']:
            return (gt_times-times)%9 == 0
        else:
            return gt_times == times