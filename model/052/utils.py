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
    "Motor Head":"part_00",
    "Eject Button":"part_05",
    "Speed Control":"part_03",
    "Tilt Release Button":"part_04"
}

class model_status(mu.LockController):
    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
    


    def auto_check(self,button_contact):
        if self.get_button_status(gt_parts["Tilt Release Button"]):
            self.appliance_statuas['lock'] = 0
        else:
            self.appliance_statuas['lock'] = 1

        self.lock_part(gt_parts["Motor Head"])

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Speed Control']:
            return (gt_times-times)%7 == 0
        else:
            return gt_times == times