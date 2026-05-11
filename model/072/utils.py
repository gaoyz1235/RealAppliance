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
    "Lid":"part_08",
    "Color Button":"part_01",
    "Menu Button":"part_04",
    "Loaf Size Button":"part_02",
    "Start/Stop Button":"part_00",
    "+ Button":"part_07",
    "- Button":"part_03"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    timer = 0


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (155,155,155)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['menu'] = 0
        self.appliance_status['size'] = 0
        self.appliance_status['color'] = 0
        self.appliance_status['process'] = 0

        self.time_plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.color_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.loaf_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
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
        self.menu_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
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
                    self.appliance_status["process"] = 2 
                    self.min = 0
                elif self.min == 0:
                    self.hour = self.hour-1
                    self.min = 59
                else :
                    self.min = self.min-1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        time_plus_value = self.time_plus_sensor.get_current_frame()
        if time_plus_value['in_contact'] == True or button_contact[gt_parts['+ Button']]:
            if self.hour != 12: 
                self.hour = self.hour+1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        time_minor_value = self.time_minor_sensor.get_current_frame()
        if time_minor_value['in_contact'] == True or button_contact[gt_parts['- Button']]:
            if self.hour != 0: 
                self.hour = self.hour-1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        color_value = self.color_sensor.get_current_frame()
        if color_value['in_contact'] == True or button_contact[gt_parts['Color Button']]:
            self.appliance_status["color"] = (self.appliance_status["color"]+1)%3

        loaf_value = self.loaf_sensor.get_current_frame()
        if loaf_value['in_contact'] == True or button_contact[gt_parts['Loaf Size Button']]:
            self.appliance_status["size"] = (self.appliance_status["size"]+1)%2

        menu_value = self.menu_sensor.get_current_frame()
        if menu_value['in_contact'] == True or button_contact[gt_parts['Menu Button']]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%12

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Stop Button']]:
            if self.hour == 0 and self.min == 0:
                self.appliance_status["process"] = 2
            else:
                self.appliance_status["process"] = 1

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Color Button']:
            return (gt_times-times)%3 == 0
        if part == gt_parts['Loaf Size Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Menu Button']:
            return (gt_times-times)%12 == 0
        else:
            return gt_times == times