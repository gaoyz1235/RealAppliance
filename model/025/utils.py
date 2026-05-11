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
    "Front Cover":"part_03",
    "Start/Stop Button":"part_01",
    "Hold to Clean Button":"part_02"
}

class model_status(mu.LogoController):
    appliance_status={
        "process" : 0,
        "clean" : 0
    }

    def set_marks(self):
        if self.appliance_status["process"] == 1:
            screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_03")
            screen_material.set_texture(f"model/025/textures/025_00_Alb.jpg")
            screen_material.set_project_uvw(False)
        else:
            screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_03")
            screen_material.set_texture(f"model/025/textures/025_black_Alb.png")
            screen_material.set_project_uvw(False)

        if self.appliance_status["clean"] == 1:
            screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_02")
            screen_material.set_texture(f"model/025/textures/025_01_Alb.jpg")
            screen_material.set_project_uvw(False)
        else:
            screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_02")
            screen_material.set_texture(f"model/025/textures/025_black_Alb.png")
            screen_material.set_project_uvw(False)



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)   
        self.appliance_status['process'] = 0
        self.appliance_status['clean'] = 0

        self.set_marks()

        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.clean_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Stop Button']]:
            if self.appliance_status["process"] == 1:
                self.appliance_status["process"] = 0
            elif self.appliance_status["process"] == 0:
                self.appliance_status["process"] = 1
            self.set_marks()

        clean_value = self.clean_sensor.get_current_frame()
        if clean_value['in_contact'] == True or button_contact[gt_parts['Hold to Clean Button']]:
            if self.appliance_status["clean"] == 1:
                self.appliance_status["clean"] = 0
            elif self.appliance_status["clean"] == 0:
                self.appliance_status["clean"] = 1
            self.set_marks()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Hold to Clean Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Start/Stop Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times