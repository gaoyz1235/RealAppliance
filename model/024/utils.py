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
    "Door":"part_07",
    "Open Door Button":"part_11",
    "Variable-frequency microwave Button":"part_06",
    "Variable-frequency speed baking Button":"part_09",
    "Single-sided Barbecue Button":"part_01",
    "Auto Cooking Button":"part_02",
    "Knob":"part_03",
    "Pause/Cancel Button":"part_04",
    "Confirm/Start Button":"part_08",
    "Plate":"part_10"
}

class model_status(mu.OpenDoorController,mu.LightController,mu.MotorController,mu.ScreenController):
    temp_move = 0
    hour = 0
    min = 0
    timer = 0
    time_degree = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)   
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "00:00"
        self.prim_path = prim_path
        self.screen_path = f"{prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['mode'] = "none"
        self.time_degree = self.get_joint_status(gt_parts['Knob'])

        self.micro_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.barbecue_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.single_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.auto_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.cancel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    


    def auto_check(self,button_contact):
        if self.appliance_status["process"] == 1:
            self.timer =  self.timer+1
            if self.timer == 3600:
                self.timer = 0
                if self.hour == 0 and self.min == 1:
                    self.appliance_status["process"] = 0 
                    self.min = 0
                elif self.min == 0:
                    self.hour = self.hour-1
                    self.min = 59
                else :
                    self.min = self.min-1
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()

        self.open_door_with_button(gt_parts['Door'],gt_parts['Open Door Button'])

        if abs(self.get_joint_status(gt_parts['Knob'],)-self.time_degree) > 0.6981317:
            self.time_degree = self.get_joint_status(gt_parts['Knob'])
            self.min += 10
            self.hour += int(self.min/60)
            self.min = self.min%60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Confirm/Start Button']]:
            self.appliance_status["process"] = 1
        cancel_value = self.cancel_sensor.get_current_frame()
        if cancel_value['in_contact'] == True or button_contact[gt_parts['Pause/Cancel Button']]:
            self.appliance_status["process"] = 0

        self.inner_light()

        micro_value = self.micro_sensor.get_current_frame()
        if micro_value['in_contact'] == True or button_contact[gt_parts['Variable-frequency microwave Button']]:
            self.appliance_status["mode"] = "micro"
        barbecue_value = self.barbecue_sensor.get_current_frame()
        if barbecue_value['in_contact'] == True or button_contact[gt_parts['Single-sided Barbecue Button']]:
            self.appliance_status["mode"] = "barbecue"
        single_value = self.single_sensor.get_current_frame()
        if single_value['in_contact'] == True or button_contact[gt_parts['Single-sided Barbecue Button']]:
            self.appliance_status["mode"] = "single"
        auto_value = self.auto_sensor.get_current_frame()
        if auto_value['in_contact'] == True or button_contact[gt_parts['Auto Cooking Button']]:
            self.appliance_status["mode"] = "auto"

        self.motor_plate(gt_parts["Plate"])

    def evaluation(self,part,gt_times,times):
        return gt_times == times