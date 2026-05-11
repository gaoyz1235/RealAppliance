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
    "Top Cover":"part_02",
    "Power ON/OFF Button":"part_03"
}

class model_status(mu.BasicController):


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['process'] = 0
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Power ON/OFF Button']]:
            if self.appliance_status["process"] == 1:
                self.appliance_status["process"] = 0
            elif self.appliance_status["process"] == 0:
                self.appliance_status["process"] = 1

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Power ON/OFF Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times