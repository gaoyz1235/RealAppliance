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
import importlib
import os

gt_parts={
    "Tempereed Glass Doors(L)":"part_00",
    "Tempereed Glass Doors(R)":"part_01",
    "Upper Element Temperature Dial":"part_05",
    "Function Dial":"part_03",
    "Lower Element Temperature Dial":"part_06",
    "Timer Dial":"part_07"
}

class model_status(mu.LightController,mu.CountdownController):

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)

    def auto_check(self,button_contact):
        self.knob_countdown(gt_parts['Timer Dial'])

        self.inner_light()

    def evaluation(self,part,gt_times,times):
        return gt_times == times