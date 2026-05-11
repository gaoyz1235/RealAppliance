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
    "Door":"part_01",
    "Thermostat Knob":"part_02",
    "Function Knob":"part_03",
    "Timer Knob":"part_04"
}

class model_status(mu.CountdownController,mu.LightController):
    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.prim_path = prim_path

    def auto_check(self,button_contact):
        self.knob_countdown(gt_parts["Timer Knob"],0.00001454)
        self.inner_light()

    def evaluation(self,part,gt_times,times):
        return gt_times == times