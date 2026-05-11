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
    "Door":"part_00",
    "Microwave Button":"part_05",
    "Air Fry Button":"part_09",
    "Broil Button":"part_06",
    "Convection Button":"part_10",
    "Combi. Button":"part_07",
    "Pro Defrost Button":"part_02",
    "Kit. Timer Clock Button":"part_08",
    "Sound On/Off Lock 3s Button":"part_11",
    "Stop/Cancel Button":"part_14",
    "Knob":"part_04",
    "Start/+30s Button":"part_04",
    "Plate":"part_12"
}

class model_status(mu.ScreenController,mu.LightController,mu.MotorController):

    timer = 0
    min = 0
    hour = 0
    time_degree = 0


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['sound'] = 1
        self.appliance_status['mode'] = "microwave"
        self.time_degree = self.get_joint_status(gt_parts['Kit. Timer Clock Button'])

        self.micro_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.convection_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.combi_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.airfry_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.broil_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.defrost_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.cancel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_14/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.sound_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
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

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/+30s Button']]:
            if self.appliance_status["process"] == 0:
                self.appliance_status["process"] = 1
            elif self.appliance_status["process"] == 1:
                self.appliance_status["process"] = 2
        cancel_value = self.cancel_sensor.get_current_frame()
        if cancel_value['in_contact'] == True or button_contact[gt_parts['Stop/Cancel Button']]:
            self.appliance_status["process"] = 0

        self.inner_light()
        self.motor_plate(gt_parts["Plate"])

        if abs(self.get_joint_status(gt_parts['Kit. Timer Clock Button'])-self.time_degree) > 0.17453293:
            self.time_degree = self.get_joint_status(gt_parts['Kit. Timer Clock Button'])
            self.min += 1
            self.hour += int(self.min/60)
            self.min = self.min%60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

        sound_value = self.sound_sensor.get_current_frame()
        if sound_value['in_contact'] == True or button_contact[gt_parts['Sound On/Off Lock 3s Button']]:
            self.appliance_status["sound"] = (self.appliance_status["sound"]+1)%2

        micro_value = self.micro_sensor.get_current_frame()
        if micro_value['in_contact'] == True or button_contact[gt_parts['Microwave Button']]:
            self.appliance_status["mode"] = "micro"
        convection_value = self.convection_sensor.get_current_frame()
        if convection_value['in_contact'] == True or button_contact[gt_parts['Convection Button']]:
            self.appliance_status["mode"] = "convection"
        combi_value = self.combi_sensor.get_current_frame()
        if combi_value['in_contact'] == True or button_contact[gt_parts['Combi. Button']]:
            self.appliance_status["mode"] = "combi"
        airfry_value = self.airfry_sensor.get_current_frame()
        if airfry_value['in_contact'] == True or button_contact[gt_parts['Air Fry Button']]:
            self.appliance_status["mode"] = "airfry"
        defrost_value = self.defrost_sensor.get_current_frame()
        if defrost_value['in_contact'] == True or button_contact[gt_parts['Pro Defrost Button']]:
            self.appliance_status["mode"] = "defrost"
        broil_value = self.broil_sensor.get_current_frame()
        if broil_value['in_contact'] == True or button_contact[gt_parts['Broil Button']]:
            self.appliance_status["mode"] = "broil"

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Sound On/Off Lock 3s Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times