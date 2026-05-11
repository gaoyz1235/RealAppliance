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
    "Oven Door":"part_04",
    "Power Selector Knob":"part_01",
    "Time Selector Knob":"part_02",
    "Open Door Button":"part_05",
    "Plate":"part_00"
}

class model_status(mu.CountdownController,mu.OpenDoorController,mu.LightController,mu.MotorController):
    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)

    def auto_check(self,button_contact):
        self.open_door_with_button(gt_parts["Oven Door"],gt_parts["Open Door Button"])

        self.knob_countdown(gt_parts['Time Selector Knob'],0.00004834)

        self.inner_light()
        self.motor_plate(gt_parts["Plate"])

    def evaluation(self,part,gt_times,times):
        return gt_times == times