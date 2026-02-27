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
    "Lid":"part_05",
    "Menu Left Button":"part_00",
    "Menu Right Button":"part_06",
    "Time Left Button":"part_03",
    "Time Right Button":"part_07",
    "Color Button":"part_04",
    "Cancel Button":"part_01",
    "Start Button":"part_02"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    timer = 0
    mark_bool = {}



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)  

        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.texture_path = screen_file['Texture']
        self.number_str = "00:00"
        self.screen_status.bg_color= (155,155,155)
        self.screen_status.mark ={}
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        self.update_screen()

        self.appliance_status['process'] = 0
        self.appliance_status['menu'] = 0
        self.appliance_status['color'] = "dark"

        self.time_right_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_left_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.color_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.cancel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_left_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_right_sensor = ContactSensor(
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

        time_right_value = self.time_right_sensor.get_current_frame()
        if time_right_value['in_contact'] == True or button_contact[gt_parts["Time Right Button"]]:
            if self.hour != 12: 
                self.min = self.min+10
                if self.min >= 60:
                    self.hour = self.hour+1
                    self.min = self.min-60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        time_left_value = self.time_left_sensor.get_current_frame()
        if time_left_value['in_contact'] == True or button_contact[gt_parts["Time Left Button"]]:
            if self.hour != 0 or self.min >= 10: 
                self.min = self.min-10
                if self.min < 0:
                    self.hour = self.hour-1
                    self.min = self.min+60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        color_value = self.color_sensor.get_current_frame()
        if color_value['in_contact'] == True or button_contact[gt_parts["Color Button"]]:
            if self.appliance_status["color"] == "light":
                self.mark_bool["Light Color"] = False
                self.mark_bool["Medium Color"] = True
                self.appliance_status["color"] = "standard"
            elif self.appliance_status["color"] == "standard":
                self.mark_bool["Medium Color"] = False
                self.mark_bool["Dark Color"] = True
                self.appliance_status["color"] = "dark"
            elif self.appliance_status["color"] == "dark":
                self.mark_bool["Dark Color"] = False
                self.mark_bool["Light Color"] = True
                self.appliance_status["color"] = "light"
            self.update_screen()

        menu_right_value = self.menu_right_sensor.get_current_frame()
        if menu_right_value['in_contact'] == True or button_contact[gt_parts["Menu Right Button"]]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%5

        menu_left_value = self.menu_left_sensor.get_current_frame()
        if menu_left_value['in_contact'] == True or button_contact[gt_parts["Menu Left Button"]]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]-1)%5

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts["Start Button"]]:
            self.appliance_status["process"] = 1

        cancel_value = self.cancel_sensor.get_current_frame()
        if cancel_value['in_contact'] == True or button_contact[gt_parts["Cancel Button"]]:
            self.appliance_status["process"] = 0
            self.hour = 0
            self.min = 0
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts["Menu Right Button"] or part == gt_parts["Menu Left Button"]:
            return (gt_times-times)%5 == 0
        if part == gt_parts["Color Button"]:
            return (gt_times-times)%3 == 0
        else:
            return gt_times == times