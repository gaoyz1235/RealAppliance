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
    "Glass Lid":"part_03",
    "Temp Button":"part_01",
    "Hours Button":"part_02",
    "On/Off Button":"part_00"
}

class model_status(mu.BasicController):
    appliance_status={
        "temp":0,
        "hour":0,
        "process":0
    }


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['temp'] = 0
        self.appliance_status['hour'] = 0
        self.appliance_status['process'] = 0
        self.temp_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.hour_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.on_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    


    def auto_check(self,button_contact):
        temp_value = self.temp_sensor.get_current_frame()
        if temp_value['in_contact'] == True or button_contact[gt_parts['Temp Button']]:
            self.appliance_status["temp"] = (self.appliance_status["temp"]+1)%3
        hour_value = self.hour_sensor.get_current_frame()
        if hour_value['in_contact'] == True or button_contact[gt_parts['Hours Button']]:
            self.appliance_status["hour"] = (self.appliance_status["hour"]+1)%5
        on_value = self.on_sensor.get_current_frame()
        if on_value['in_contact'] == True or button_contact[gt_parts['On/Off Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2


    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Temp Button']:
            return (gt_times-times)%3 == 0
        if part == gt_parts['Hours Button']:
            return (gt_times-times)%5 == 0
        if part == gt_parts['On/Off Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times