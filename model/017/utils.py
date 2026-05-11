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
    "Lid":"part_06",
    "Sauce Button":"part_12",
    "Smoothie Button":"part_11",
    "Blend Button":"part_02",
    "Reservation Button":"part_00",
    "Start/Stop Button":"part_03",
    "Function Button":"part_10",
    "Hot Sterilization Button":"part_09"
}

class model_status(mu.ScreenController):

    hour = 6
    min = 0
    timer = 0
    mark_bool={}


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "06:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.mark = {}
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        self.update_screen()

        self.appliance_status['menu'] = 1
        self.appliance_status['process'] = 0

        self.menu_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.sauce_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_12/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.smoothie_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.reservation_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        if self.appliance_status["process"] == 2:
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

        menu_value = self.menu_sensor.get_current_frame()
        if menu_value['in_contact'] == True or button_contact[gt_parts['Function Button']]:
            if self.appliance_status["menu"] != "sauce" and self.appliance_status["menu"] != "smoothie":
                self.appliance_status["menu"] = (self.appliance_status["menu"] +1)%8
            else:
                self.appliance_status["menu"] = 1
        sauce_value = self.sauce_sensor.get_current_frame()
        if sauce_value['in_contact'] == True or button_contact[gt_parts['Sauce Button']]:
            self.appliance_status["menu"] = "sauce"
            self.mark_bool["Sauce"] = not self.mark_bool["Sauce"]
            self.update_screen()
        smoothie_value = self.smoothie_sensor.get_current_frame()
        if smoothie_value['in_contact'] == True or button_contact[gt_parts['Smoothie Button']]:
            self.appliance_status["menu"] = "smoothie"
            self.mark_bool["Ice"] = not self.mark_bool["Ice"]
            self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Stop Button']]:
            if self.appliance_status["process"] == 0 or self.appliance_status["process"] == 1:
                self.appliance_status["process"] = 2
            else:
                self.appliance_status["process"] = 0
        
        reservation_value = self.reservation_sensor.get_current_frame()
        if reservation_value['in_contact'] == True or button_contact[gt_parts['Reservation Button']]:
            if self.appliance_status["process"] == 0:
                self.appliance_status["process"] = 1
                self.hour = 6
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["process"] == 1:
                if self.hour == 12:
                    self.hour = 0
                    self.min = 30
                    self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                    self.update_screen()
                else:
                    self.min = self.min+30
                    if self.min > 60:
                        self.hour = self.hour+1
                        self.min = self.min - 60
                    self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                    self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Function Button']:
            return (gt_times-times)%8 == 0
        if part == gt_parts['Start/Stop Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times