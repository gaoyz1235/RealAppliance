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
    "Lid":"part_06",
    "Open Button":"part_08",
    "Energy Saving/Reservation Button":"part_03",
    "Defluorination/Reboiling Button":"part_05",
    "Water Button":"part_07",
    "Lock/Unlock Button":"part_04",
    "Weak alkaline water Button":"part_02",
    "Choose Button":"part_00"
}

class model_status(mu.LockController,mu.ScreenController,mu.OpenDoorController):

    temp = 0
    hour = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (100,100,100)
        self.number_str = "80"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['weak'] = 0
        self.appliance_status['defluorination'] = 0
        self.appliance_status['setting'] = "temp"

        self.weak_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.defluorination_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.open_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.lock_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.reservation_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.choose_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )



    def auto_check(self,button_contact):
        if self.appliance_status["lock"] != 1:
            self.open_door_with_button(gt_parts["Lid"],gt_parts['Open Button'])

        lock_value = self.lock_sensor.get_current_frame()
        if lock_value['in_contact'] == True or button_contact[gt_parts['Lock/Unlock Button']]:
            self.appliance_status["lock"] = (self.appliance_status["lock"]+1)%2
        self.lock_part(gt_parts["Lid"])

        weak_value = self.weak_sensor.get_current_frame()
        if weak_value['in_contact'] == True or button_contact[gt_parts['Weak alkaline water Button']]:
            self.appliance_status["weak"] = (self.appliance_status["weak"]+1)%2
        defluorination_value = self.defluorination_sensor.get_current_frame()
        if defluorination_value['in_contact'] == True or button_contact[gt_parts['Defluorination/Reboiling Button']]:
            self.appliance_status["defluorination"] = (self.appliance_status["defluorination"]+1)%2

        choose_value = self.choose_sensor.get_current_frame()
        if choose_value['in_contact'] == True or button_contact[gt_parts['Choose Button']]:
            if self.appliance_status["setting"] != "temp":
                self.appliance_status["setting"] = "temp"
                self.temp = 80
                self.number_str = str(self.temp)
                self.update_screen()
            else:
                if self.temp == 80:
                    self.temp = 90
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 90:
                    self.temp = 98
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 98:
                    self.temp = 60
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 60:
                    self.temp = 80
                    self.number_str = str(self.temp)
                    self.update_screen()

        reservation_value = self.reservation_sensor.get_current_frame()
        if reservation_value['in_contact'] == True or button_contact[gt_parts['Energy Saving/Reservation Button']]:
            if self.appliance_status["setting"] == "temp":
                self.appliance_status["setting"] = "time"
                self.hour = 4
                self.number_str = str(self.hour)
                self.update_screen()
            elif self.appliance_status["setting"] == "time":
                self.hour = self.hour+1
                if self.hour == 11:
                    self.appliance_status["setting"] = "smart"
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.hour ==12:
                    self.hour = 4
                    self.number_str = str(self.hour)
                    self.update_screen()
                else:
                    self.number_str = str(self.hour)
                    self.update_screen()
            elif self.appliance_status["setting"] == "smart":
                self.appliance_status["setting"] == "time"

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Choose Button']:
            return (gt_times-times)%4 == 0
        if part == gt_parts['Defluorination/Reboiling Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Energy Saving/Reservation Button']:
            return (gt_times-times)%9 == 0
        if part == gt_parts['Lock/Unlock Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Weak alkaline water Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times