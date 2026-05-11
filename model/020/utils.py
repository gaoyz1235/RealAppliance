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
    "Oven Door":"part_06",
    "Time Entru Knob":"part_05",
    "20% Power Button":"part_01",
    "50% Power Button":"part_03",
    "70% Power Button":"part_04",
    "100% Power Button":"part_02"
}

class model_status(mu.MagnificentController,mu.CountdownController,mu.LightController):


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)

        self.appliance_status["fire"]=100
        self.fire20_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.fire50_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.fire70_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.fire100_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        fire20_value = self.fire20_sensor.get_current_frame()
        if fire20_value['in_contact'] == True or button_contact[gt_parts['20% Power Button']]:
            self.appliance_status["fire"] = 20
        fire50_value = self.fire50_sensor.get_current_frame()
        if fire50_value['in_contact'] == True or button_contact[gt_parts['50% Power Button']]:
            self.appliance_status["fire"] = 50
        fire70_value = self.fire70_sensor.get_current_frame()
        if fire70_value['in_contact'] == True or button_contact[gt_parts['70% Power Button']]:
            self.appliance_status["fire"] = 70
        fire100_value = self.fire100_sensor.get_current_frame()
        if fire100_value['in_contact'] == True or button_contact[gt_parts['100% Power Button']]:
            self.appliance_status["fire"] = 100

        self.knob_countdown(gt_parts["Time Entru Knob"])
        self.inner_light()
        self.magnificent_close(gt_parts['Oven Door'])

    def evaluation(self,part,gt_times,times):
        return gt_times == times