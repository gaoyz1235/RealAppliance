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
    "Door": "part_03",
    "Power Button": "part_02",
    "Start/Pause Button": "part_06",
    "Preset Button": "part_01",
    "Temp Button": "part_10",
    "Time Button": "part_09",
    "Smart Button": "part_08",
    "Bulky Button": "part_04",
    "Wrinkle Guard Button": "part_07"
}

class model_status(mu.ScreenController,mu.MagnificentController):

    timer = 0
    hour = 0
    min = 0

    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_statusb.bg_color= (0,0,0)
        self.number_str = "00:00"
        self.screen_path = f"{prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.mark = {}
        self.mark_bool = {}
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        self.mark_bool['High'] = True
        

        self.appliance_status["power"] = 0
        self.appliance_status["preset"] = 0
        self.appliance_status["smart"] = 0
        self.appliance_status["bulky"] = 0
        self.appliance_status["process"] = 0
        self.appliance_status["temp"] = 0
        self.appliance_status["time"] = 0
        self.update_screen()
        self.power_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.preset_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.temp_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.bulky_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.smart_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )

    

    def auto_check(self,button_contact):
        self.magnificent_close(gt_parts['Door'])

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

        power_value = self.power_sensor.get_current_frame()
        if power_value['in_contact'] == True or button_contact[gt_parts['Power Button']]:
            self.appliance_status["power"] = (self.appliance_status["power"]+1)%2
            self.update_screen()
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
        preset_value = self.preset_sensor.get_current_frame()
        if preset_value['in_contact'] == True or button_contact[gt_parts['Preset Button']]:
            self.appliance_status["preset"] = (self.appliance_status["preset"]+1)%5
            if self.appliance_status["preset"] == 1:
                self.hour = 1
                self.min = 0
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["preset"] == 2:
                self.hour = 2
                self.min = 0
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["preset"] == 3:
                self.hour = 4
                self.min = 0
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["preset"] == 4:
                self.hour = 8
                self.min = 0
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
        
        time_value = self.time_sensor.get_current_frame()
        if time_value['in_contact'] == True or button_contact[gt_parts['Time Button']]:
            self.appliance_status["time"] = (self.appliance_status["time"]+1)%5
            if self.appliance_status["time"] == 1:
                self.hour = 0
                self.min = 30
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["time"] == 2:
                self.hour = 1
                self.min = 0
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["time"] == 3:
                self.hour = 1
                self.min = 30
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
            elif self.appliance_status["time"] == 4:
                self.hour = 2
                self.min = 0
                self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                self.update_screen()
        temp_value = self.temp_sensor.get_current_frame()
        if temp_value['in_contact'] == True or button_contact[gt_parts['Temp Button']]:
            self.appliance_status["temp"] = (self.appliance_status["temp"]+1)%3
            if self.appliance_status["temp"] == 0:
                self.mark_bool['High'] = True
                self.mark_bool['Med'] = False
                self.mark_bool['Airing'] = False
            elif self.appliance_status["temp"] == 1:
                self.mark_bool['High'] = False
                self.mark_bool['Med'] = True
                self.mark_bool['Airing'] = False
            elif self.appliance_status["temp"] == 2:
                self.mark_bool['High'] = False
                self.mark_bool['Med'] = False
                self.mark_bool['Airing'] = True
            self.update_screen()
        bulky_value = self.bulky_sensor.get_current_frame()
        if bulky_value['in_contact'] == True or button_contact[gt_parts['Bulky Button']]:
            self.appliance_status["bulky"] = (self.appliance_status["bulky"]+1)%2
        smart_value = self.smart_sensor.get_current_frame()
        if smart_value['in_contact'] == True or button_contact[gt_parts['Smart Button']]:
            self.appliance_status["smart"] = (self.appliance_status["smart"]+1)%2

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Power Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Start/Pause Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Smart Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Bulky Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Temp Button']:
            return (gt_times-times)%3 == 0
        if part == gt_parts['Preset Button']:
            return (gt_times-times)%5 == 0
        if part == gt_parts['Time Button']:
            return (gt_times-times)%4 == 0
        else:
            return gt_times == times