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
    "Basket":"part_00",
    "Air Fry Button":"part_11",
    "Roast Button":"part_10",
    "Reheat Button":"part_09",
    "Dehydrate Button":"part_08",
    "Start/Pause Button":"part_02",
    "Power Button":"part_04",
    "Temp up Button":"part_03",
    "Temp down Button":"part_06",
    "Time up Button":"part_05",
    "Time down Button":"part_07"
}

class model_status(mu.ScreenController):
    min = 0
    temp = 100
    timer = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.number_str = "00:00"
        self.screen_status.bg_color= (0,0,0)
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['process'] = 0
        self.appliance_status['power'] = 0
        self.appliance_status['menu'] = 0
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
        self.time_plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu1_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu2_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu3_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu4_sensor = ContactSensor(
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
                if self.min == 1:
                    self.appliance_status["process"] = 0 
                    self.min = 0
                else :
                    self.min = self.min-1
                self.number_str = str(self.min)
                self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        
        time_plus_value = self.time_plus_sensor.get_current_frame()
        if time_plus_value['in_contact'] == True or button_contact[gt_parts['Time up Button']]:
            self.min = self.min+2
            self.number_str = str(self.min)
            self.update_screen()
        time_minor_value = self.time_minor_sensor.get_current_frame()
        if time_minor_value['in_contact'] == True or button_contact[gt_parts['Time down Button']]:
            self.min = self.min-2
            self.number_str = str(self.min)
            self.update_screen()

        temp_plus_value = self.temp_plus_sensor.get_current_frame()
        if temp_plus_value['in_contact'] == True or button_contact[gt_parts['Temp up Button']]:
            self.temp = self.temp+25
            self.number_str = str(self.temp)
            self.update_screen()
        temp_minor_value = self.temp_minor_sensor.get_current_frame()
        if temp_minor_value['in_contact'] == True or button_contact[gt_parts['Temp down Button']]:
            self.temp = self.temp-25
            self.number_str = str(self.temp)
            self.update_screen()

        menu1_value = self.menu1_sensor.get_current_frame()
        if menu1_value['in_contact'] == True or button_contact[gt_parts['Air Fry Button']]:
            self.appliance_status["menu"] = 1
        menu2_value = self.menu2_sensor.get_current_frame()
        if menu2_value['in_contact'] == True or button_contact[gt_parts['Roast Button']]:
            self.appliance_status["menu"] = 2
        menu3_value = self.menu3_sensor.get_current_frame()
        if menu3_value['in_contact'] == True or button_contact[gt_parts['Dehydrate Button']]:
            self.appliance_status["menu"] = 3
        menu4_value = self.menu4_sensor.get_current_frame()
        if menu4_value['in_contact'] == True or button_contact[gt_parts['Reheat Button']]:
            self.appliance_status["menu"] = 4

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Start/Pause Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times