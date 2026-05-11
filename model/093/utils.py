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
    "开盖按钮":"part_04",
    "特色键":"part_03",
    "香浓粥":"part_02",
    "柴火饭":"part_07",
    "保温/取消键":"part_06",
    "开始键":"part_05",
    "时间调节键+":"part_01",
    "时间调节键-":"part_09",
    "饭类":"part_08",
    "预约":"part_11",
    "上盖":"part_00"
}

class model_status(mu.ScreenController,mu.OpenDoorController):
    hour = 0
    min = 0
    timer = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)   
        self.screen_status.texture_path = screen_file['Texture']
        self.bg_color= (0,0,0)
        self.number_str = "00:00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_['process'] = 0
        self.appliance_['menu'] = 0

        self.rice_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.special_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.cancel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu1_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu2_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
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

        self.open_door_with_button(gt_parts["上盖"],gt_parts["开盖按钮"])
        
        plus_value = self.plus_sensor.get_current_frame()
        if plus_value['in_contact'] == True or button_contact[gt_parts['时间调节键+']]:
            hour = self.hour
            if hour != 3: 
                self.min = self.min+1
                if self.min > 60:
                    self.hour = self.hour+1
                    self.min = self.min-60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
        minor_value = self.minor_sensor.get_current_frame()
        if minor_value['in_contact'] == True or button_contact[gt_parts['时间调节键-']]:
            hour = self.hour
            if hour != 1: 
                self.min = self.min-1
                if self.min < 0:
                    self.hour = self.hour-1
                    self.min = self.min+60
                self.number_str = str(hour).zfill(2) + ":" + str(min).zfill(2)
                self.update_screen()
        special_value = self.special_sensor.get_current_frame()
        if special_value['in_contact'] == True or button_contact[gt_parts['特色键']]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%6
            if self.appliance_status["menu"] ==1:
                self.hour = 2
                self.min = 0
                self.update_screen()
            elif self.appliance_status["menu"] ==2:
                self.hour = 0
                self.min = 30
                self.update_screen()
            elif self.appliance_status["menu"] ==3:
                self.hour = 0
                self.min = 20
                self.update_screen()
            elif self.appliance_status["menu"] ==4:
                self.hour = 1
                self.min = 30
                self.update_screen()
            elif self.appliance_status["menu"] ==5:
                self.hour = 0
                self.min = 15
                self.update_screen()
            
        if special_value['in_contact'] == True or button_contact[gt_parts['饭类']]:
            self.appliance_status["menu"] = ((self.appliance_status["menu"]+1)%6) +5
            if self.appliance_status["menu"] ==6:
                self.hour = 1
                self.min = 0
                self.update_screen()
            elif self.appliance_status["menu"] ==7:
                self.hour = 1
                self.min = 10
                self.update_screen()
            elif self.appliance_status["menu"] ==8:
                self.hour = 0
                self.min = 45
                self.update_screen()
            elif self.appliance_status["menu"] ==9:
                self.hour = 0
                self.min = 25
                self.update_screen()
            elif self.appliance_status["menu"] ==10:
                self.hour = 1
                self.min = 30
                self.update_screen()

        menu1_value = self.menu1_sensor.get_current_frame()
        if menu1_value['in_contact'] == True or button_contact[gt_parts['香浓粥']]:
            self.appliance_status["menu"] = 6
            self.hour = 1
            self.min = 0
            self.update_screen()
        menu2_value = self.menu2_sensor.get_current_frame()
        if menu2_value['in_contact'] == True or button_contact[gt_parts['柴火饭']]:
            self.appliance_status["menu"] = 9
            self.hour = 0
            self.min = 25
            self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['开始键']]:
            self.appliance_status["process"] = 1
        cancel_value = self.cancel_sensor.get_current_frame()
        if cancel_value['in_contact'] == True or button_contact[gt_parts['保温/取消键']]:
            self.appliance_status["process"] = 0
    
    def evaluation(self,part,gt_times,times):
        return gt_times == times