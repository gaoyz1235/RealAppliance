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
    "Power Button":"part_04",
    "Light Button":"part_13",
    "Time up Button":"part_02",
    "Time down Button":"part_15",
    "Temperature left Button":"part_03",
    "Temperature right Button":"part_08",
    "Shade left Button":"part_10",
    "Shade right Button":"part_11",
    "Toast Button":"part_01",
    "Frozen Waffle Button":"part_06",
    "Reheat Roll Button":"part_07",
    "Frozen Pizza Button":"part_12",
    "Reheat Quick Button":"part_14",
    "Frozen Hash Brown Button":"part_09"
}

class model_status(mu.ScreenController,mu.LightController):
    timer = 0
    min = 0


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "0"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['temp'] = 0
        self.appliance_status['shade'] = 0
        self.appliance_status['menu'] = 0
        self.appliance_status['power'] = 0
        self.update_screen()
        self.time_up_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_down_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_15/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.light_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_13/Contact_Sensor",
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
        self.shade_left_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade_right_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_left_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_right_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_1_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_2_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_3_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_4_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_12/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_5_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_14/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_6_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        if self.appliance_status['process'] == 1:
            self.timer = self.timer+1
            if self.timer == 1800:
                self.appliance_status['process'] = 2
                self.timer = 0
        elif self.appliance_status['process'] == 2:
            self.timer = self.timer+1
            if self.timer == 3600:
                if self.min == 1:
                    self.appliance_status["process"] = 0 
                    self.min = 0
                else:
                    self.min = self.min-1
                self.number_str = str(self.min)
                self.update_screen()

        time_up_value = self.time_up_sensor.get_current_frame()
        if time_up_value['in_contact'] == True or button_contact[gt_parts['Time up Button']]:
            min = int(self.number_str)
            if min != 99:
                min += 1
                print(min)
                self.number_str = str(min)
                self.update_screen()

        time_down_value = self.time_down_sensor.get_current_frame()
        if time_down_value['in_contact'] == True or button_contact[gt_parts['Time down Button']]:
            min = int(self.number_str)
            if min != 0:
                min -= 1
                self.number_str = str(min)
                self.update_screen()

        temp_left_value = self.temp_left_sensor.get_current_frame()
        if temp_left_value['in_contact'] == True or button_contact[gt_parts['Temperature left Button']]:
            self.appliance_status["temp"] = (self.appliance_status["temp"]-1)%8
        temp_right_value = self.temp_right_sensor.get_current_frame()
        if temp_right_value['in_contact'] == True or button_contact[gt_parts['Temperature right Button']]:
            self.appliance_status["temp"] = (self.appliance_status["temp"]+1)%8

        shade_left_value = self.shade_left_sensor.get_current_frame()
        if shade_left_value['in_contact'] == True or button_contact[gt_parts['Shade left Button']]:
            self.appliance_status["shade"] = (self.appliance_status["shade"]-1)%5
        shade_right_value = self.shade_right_sensor.get_current_frame()
        if shade_right_value['in_contact'] == True or button_contact[gt_parts['Shade right Button']]:
            self.appliance_status["shade"] = (self.appliance_status["shade"]+1)%5

        light_value = self.light_sensor.get_current_frame()
        if light_value['in_contact'] == True or button_contact[gt_parts['Light Button']]:
            self.appliance_status["light"] = (self.appliance_status["light"]+1)%2
        self.control_light()

        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            if self.appliance_status['power'] == 1:
                self.appliance_status['power'] = 0
            else:
                self.appliance_status['power'] = 1

        menu_1_value = self.menu_1_sensor.get_current_frame()
        if menu_1_value['in_contact'] == True or button_contact[gt_parts['Toast Button']]:
            self.appliance_status['menu'] = 1
            self.appliance_status['process'] = 1
        menu_2_value = self.menu_2_sensor.get_current_frame()
        if menu_2_value['in_contact'] == True or button_contact[gt_parts['Frozen Waffle Button']]:
            self.appliance_status['menu'] = 2
            self.appliance_status['process'] = 1
        menu_3_value = self.menu_3_sensor.get_current_frame()
        if menu_3_value['in_contact'] == True or button_contact[gt_parts['Reheat Roll Button']]:
            self.appliance_status['menu'] = 3
            self.appliance_status['process'] = 1
        menu_4_value = self.menu_4_sensor.get_current_frame()
        if menu_4_value['in_contact'] == True or button_contact[gt_parts['Frozen Pizza Button']]:
            self.appliance_status['menu'] = 4
            self.appliance_status['process'] = 1
        menu_5_value = self.menu_5_sensor.get_current_frame()
        if menu_5_value['in_contact'] == True or button_contact[gt_parts['Reheat Quick Button']]:
            self.appliance_status['menu'] = 5
            self.appliance_status['process'] = 1
        menu_6_value = self.menu_6_sensor.get_current_frame()
        if menu_6_value['in_contact'] == True or button_contact[gt_parts['Frozen Hash Brown Button']]:
            self.appliance_status['menu'] = 6
            self.appliance_status['process'] = 1

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Light Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times