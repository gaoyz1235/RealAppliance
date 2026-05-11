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
    "Lid":"part_05",
    "Open Button":"part_08",
    "Defluorination/Reboiling Button":"part_02",
    "Wash Button":"part_01",
    "Appointment Button":"part_03",
    "Choose Button":"part_00",
    "Lock/Unlock Button":"part_07",
    "Water Button":"part_06"
}

class model_status(mu.LockController,mu.OpenDoorController,mu.ScreenController):
    temp = 80
    hour = 4


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.number_str = "80"
        self.screen_status.bg_color= (0,0,0)

        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['wash'] = 0
        self.appliance_status['defluorination'] = 0
        self.appliance_status['setting'] = "temp"

        self.wash_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.defluorination_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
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
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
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
            self.open_door_with_button(gt_parts['Lid'],gt_parts['Open Button'])

        lock_value = self.lock_sensor.get_current_frame()
        if lock_value['in_contact'] == True or button_contact[gt_parts['Lock/Unlock Button']]:
            self.appliance_status["lock"] = (self.appliance_status["lock"]+1)%2
        self.lock_part(gt_parts["Lid"])

        wash_value = self.wash_sensor.get_current_frame()
        if wash_value['in_contact'] == True or button_contact[gt_parts['Wash Button']]:
            self.appliance_status["wash"] = (self.appliance_status["wash"]+1)%2
        defluorination_value = self.defluorination_sensor.get_current_frame()
        if defluorination_value['in_contact'] == True or button_contact[gt_parts['Defluorination/Reboiling Button']]:
            self.appliance_status["defluorination"] = (self.appliance_status["defluorination"]+1)%2

        choose_value = self.choose_sensor.get_current_frame()
        if choose_value['in_contact'] == True or button_contact[gt_parts['Choose Button']]:
            if self.appliance_status["setting"] != "temp":
                self.appliance_status["setting"] = "temp"
                self.temp = 90
                self.number_str = str(self.temp)
                self.update_screen()
            else:
                if self.temp == 70:
                    self.temp = 60
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 80:
                    self.temp = 70
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 90:
                    self.temp = 80
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 98:
                    self.temp =90
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 60:
                    self.temp = 45
                    self.number_str = str(self.temp)
                    self.update_screen()
                elif self.temp == 45:
                    self.temp = 98
                    self.number_str = str(self.temp)
                    self.update_screen()

        reservation_value = self.reservation_sensor.get_current_frame()
        if reservation_value['in_contact'] == True or button_contact[gt_parts['Appointment Button']]:
            if self.appliance_status["setting"] == "temp":
                self.appliance_status["setting"] = "time"
                self.hour = 2
                self.number_str = str(self.hour)
                self.update_screen()
            elif self.appliance_status["setting"] == "time":
                self.hour = self.hour+2
                if self.hour == 14:
                    self.hour = 2
                    self.number_str = str(self.temp)
                    self.update_screen()
                else:
                    self.number_str = str(self.hour)
                    self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Defluorination/Reboiling Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Lock/Unlock Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Wash Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Choose Button']:
            return (gt_times-times)%6 == 0
        if part == gt_parts['Appointment Button']:
            return (gt_times-times)%7 == 0
        else:
            return gt_times == times