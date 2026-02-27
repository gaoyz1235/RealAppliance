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
    "Lid":"part_00",
    "Reservation/Time Button":"part_03",
    "Function/Cancel Button":"part_02"
}

class model_status(mu.ScreenController):

    hour = 0
    timer = 0



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "0.0"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['menu'] = 0
        self.appliance_status['process'] = 0

        self.time_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.cancel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        if self.appliance_status["process"] == 1:
            self.timer = self.timer + 1
            if self.timer == 360:
                self.appliance_status["process"] = 2
        elif self.appliance_status["process"] == 2:
            self.timer = self.timer + 1
            if self.timer == 21600:
                if self.hour == 0.1:
                    self.hour = 0
                    self.number_str = str(self.hour)
                    self.appliance_status["process"] = 0
                    self.update_screen()
                else:
                    self.hour = self.hour-0.1
                    self.number_str = str(self.hour)
                    self.update_screen()

        time_value = self.time_sensor.get_current_frame()
        if time_value['in_contact'] == True or button_contact[gt_parts['Reservation/Time Button']]:
            if self.hour != 12: 
                self.hour = self.hour+0.5
                self.number_str = str(self.hour)
                self.update_screen()
            if self.hour == 12: 
                self.hour = 0.5
                self.number_str = str(self.hour)
                self.update_screen()
            self.appliance_status["process"] = 1
            self.timer = 0

        cancel_value = self.cancel_sensor.get_current_frame()
        if cancel_value['in_contact'] == True or button_contact[gt_parts['Function/Cancel Button']]:
            if self.appliance_status["process"] == 2:
                self.appliance_status["process"] = 0
                self.number_str = "0.0"
                self.update_screen()
            else:
                self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%6
                if self.appliance_status["menu"] ==1:
                    self.hour = 1.5
                elif self.appliance_status["menu"] ==2:
                    self.hour = 2
                elif self.appliance_status["menu"] ==3:
                    self.hour = 0.6
                elif self.appliance_status["menu"] ==4:
                    self.hour = 1.5
                elif self.appliance_status["menu"] ==5:
                    self.hour = 0
                self.update_screen()
    
    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Function/Cancel Button']:
            return (gt_times-times)%6 == 0
        else:
            return gt_times == times