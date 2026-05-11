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
    "Lever":"part_06",
    "Power Button":"part_03",
    "Bagel Button":"part_00",
    "Frozen Button":"part_04",
    "+10 Seconds Button":"part_05",
    "Eject Button":"part_02",
    "Shade Button 1":"part_07",
    "Shade Button 2":"part_08",
    "Shade Button 3":"part_11",
    "Shade Button 4":"part_09",
    "Shade Button 5":"part_12",
    "Shade Button 6":"part_10"
}

class model_status(mu.InnerSpringController,mu.ScreenController):


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "3"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        

        self.appliance_status['shade'] = 3
        self.appliance_status['+10'] = 0
        self.appliance_status['power'] = 0
        self.appliance_status['frozen'] = 0
        self.appliance_status['bagel'] = 0
        self.update_screen()
        self.frozen_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.eject_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.plus10_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.bagel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade1_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade2_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade3_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade4_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade5_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_12/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.shade6_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def pop_lever_with_button(self,lever_part,button_contact):
        if abs(self.get_joint_status(lever_part)-0.08) < 0.0001:
            self.appliance_status["lever"] = 0
        eject_value = self.eject_sensor.get_current_frame()
        if eject_value['in_contact'] == True or button_contact[gt_parts['Eject Button']]:
            if self.appliance_status["lever"] == 0:
                self.appliance_status["lever"] = 1
        if self.appliance_status["lever"] == 1:
            self.move_joint_status(0,lever_part,self.temp_lever_move)
            self.temp_move+=1
            if self.temp_move == 100:
                self.appliance_status["lever"] =2
                self.temp_move = 0

    def auto_check(self,button_contact):
        self.pop_lever_with_button(gt_parts["Lever"],button_contact)

        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
        plus10_value = self.plus10_sensor.get_current_frame()
        if plus10_value['in_contact'] == True or button_contact[gt_parts['+10 Seconds Button']]:
            self.appliance_status["+10"] = (self.appliance_status["+10"]+1)%2
        frozen_value = self.frozen_sensor.get_current_frame()
        if frozen_value['in_contact'] == True or button_contact[gt_parts['Frozen Button']]:
            self.appliance_status["frozen"] = (self.appliance_status["frozen"]+1)%2
        bagel_value = self.bagel_sensor.get_current_frame()
        if bagel_value['in_contact'] == True or button_contact[gt_parts['Bagel Button']]:
            self.appliance_status["bagel"] = (self.appliance_status["bagel"]+1)%2

        shade1_value = self.shade1_sensor.get_current_frame()
        if shade1_value['in_contact'] == True or button_contact[gt_parts['Shade Button 1']]:
            self.appliance_status["shade"] = 1
            self.number_str = "1"
            self.update_screen()
        shade2_value = self.shade2_sensor.get_current_frame()
        if shade2_value['in_contact'] == True or button_contact[gt_parts['Shade Button 2']]:
            self.appliance_status["shade"] = 2
            self.number_str = "2"
            self.update_screen()
        shade3_value = self.shade3_sensor.get_current_frame()
        if shade3_value['in_contact'] == True or button_contact[gt_parts['Shade Button 3']]:
            self.appliance_status["shade"] = 3
            self.number_str = "3"
            self.update_screen()
        shade4_value = self.shade4_sensor.get_current_frame()
        if shade4_value['in_contact'] == True or button_contact[gt_parts['Shade Button 4']]:
            self.appliance_status["shade"] = 4
            self.number_str = "4"
            self.update_screen()
        shade5_value = self.shade5_sensor.get_current_frame()
        if shade5_value['in_contact'] == True or button_contact[gt_parts['Shade Button 5']]:
            self.appliance_status["shade"] = 5
            self.number_str = "5"
            self.update_screen()
        shade6_value = self.shade6_sensor.get_current_frame()
        if shade6_value['in_contact'] == True or button_contact[gt_parts['Shade Button 6']]:
            self.appliance_status["shade"] = 6
            self.number_str = "6"
            self.update_screen()
        
    def evaluation(self,part,gt_times,times):
        return gt_times == times