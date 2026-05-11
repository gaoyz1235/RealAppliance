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
    "递减":"part_13",
    "递增":"part_12",
    "启动":"part_04",
    "电源开关":"part_00",
    "咖啡豆":"part_14",
    "咖啡粉":"part_06",
    "标准浓度":"part_10",
    "加浓":"part_05",
    "预约":"part_01",
    "保温时间":"part_11",
    "通道清洁":"part_09",
    "重加热":"part_02"
}

class model_status(mu.ScreenController):
    hour = 0
    min = 0
    timer = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)       
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]

        self.number_str = "00:00"
        self.screen_status.bg_color= (100,100,100)
        

        self.appliance_status["process"] = 0
        self.appliance_status["power"] = 0
        self.update_screen()
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.minor_sensor = ContactSensor(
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
        
        plus_value = self.plus_sensor.get_current_frame()
        if plus_value['in_contact'] == True or button_contact[gt_parts['递减']]:
            hour = self.hour
            if hour != 3: 
                self.min = self.min+1
                if self.min > 60:
                    self.hour = self.hour+1
                    self.min = self.min-60
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
        minor_value = self.minor_sensor.get_current_frame()
        if minor_value['in_contact'] == True or button_contact[gt_parts['递增']]:
            hour = self.hour
            if hour != 1: 
                self.min = self.min-1
                if self.min < 0:
                    self.hour = self.hour-1
                    self.min = self.min+60
                self.number_str = str(hour).zfill(2) + ":" + str(min).zfill(2)
                self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['启动']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['电源开关']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2

    def evaluation(self,part,gt_times,times):
        return gt_times == times