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
    "Lid":"part_03",
    "Open Door Button":"part_06",
    "Close/Cancel Button":"part_01",
    "Time Button":"part_05",
    "Reservation Button":"part_00",
    "Temperature Button":"part_04",
    "Start Button":"part_02",
    "Left Button":"part_08",
    "Right Button":"part_07"
}

class model_status(mu.ScreenController,mu.OpenDoorController):

    hour = 0
    r_hour = 0
    min = 0
    r_min = 0
    timer = 0



    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.screen_status.bg_color= (0,0,0)
        self.number_str = "00:00"
        self.prim_path = prim_path
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.update_screen()

        self.appliance_status['process'] = 0
        self.appliance_status['menu'] = 0
        self.appliance_status['warm'] = 0
        self.appliance_status['setting'] = "menu"

        self.left_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.right_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.time_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_05/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.reservation_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.warm_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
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
        self.cancel_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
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

        self.open_door_with_button(gt_parts["Lid"],gt_parts["Open Door Button"])
        
        right_value = self.right_sensor.get_current_frame()
        if right_value['in_contact'] == True or button_contact[gt_parts['Right Button']]:
            if self.appliance_status["setting"] == "menu":
                self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%10
            if self.appliance_status["setting"] == "time":
                hour = self.hour
                if hour != 3: 
                    self.min = self.min+1
                    if self.min > 60:
                        self.hour = self.hour+1
                        self.min = self.min-60
                    self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
                    self.update_screen()
            if self.appliance_status["setting"] == "reservation":
                self.r_min = self.r_min+1
                self.number_str = str(self.r_hour).zfill(2) + ":" + str(self.r_min).zfill(2)
                self.update_screen()
        left_value = self.left_sensor.get_current_frame()
        if left_value['in_contact'] == True or button_contact[gt_parts['Left Button']]:
            if self.appliance_status["setting"] == "menu":
                self.appliance_status["menu"] = (self.appliance_status["menu"]-1)%10
            if self.appliance_status["setting"] == "time":
                hour = self.hour
                if hour != 1: 
                    self.min = self.min-1
                    if self.min < 0:
                        self.hour = self.hour-1
                        self.min = self.min+60
                    self.number_str = str(hour).zfill(2) + ":" + str(min).zfill(2)
                    self.update_screen()
            if self.appliance_status["setting"] == "reservation":
                self.r_min = self.r_min-1
                self.number_str = str(self.r_hour).zfill(2) + ":" + str(self.r_min).zfill(2)
                self.update_screen()
        
        if self.appliance_status["setting"] == "menu":
            if self.appliance_status["menu"] ==1:
                self.hour = 0
                self.min = 37
            elif self.appliance_status["menu"] ==2:
                self.hour = 0
                self.min = 48
            elif self.appliance_status["menu"] ==3:
                self.hour = 0
                self.min = 30
            elif self.appliance_status["menu"] ==4:
                self.hour = 0
                self.min = 42
            elif self.appliance_status["menu"] ==5:
                self.hour = 0
                self.min = 100
            elif self.appliance_status["menu"] ==6:
                self.hour = 0
                self.min = 30
            elif self.appliance_status["menu"] ==7:
                self.hour = 1
                self.min = 0
            elif self.appliance_status["menu"] ==8:
                self.hour = 0
                self.min = 5
            elif self.appliance_status["menu"] ==9:
                self.hour = 1
                self.min = 0
            elif self.appliance_status["menu"] ==10:
                self.hour = 1
                self.min = 0
            self.update_screen()

        warm_value = self.warm_sensor.get_current_frame()
        if warm_value['in_contact'] == True or button_contact[gt_parts['Temperature Button']]:
            self.appliance_status["warm"] = (self.appliance_status["warm"]+1)%2
        time_value = self.time_sensor.get_current_frame()
        if time_value['in_contact'] == True or button_contact[gt_parts['Time Button']]:
            self.appliance_status["mode"] = "time"
        reservation_value = self.reservation_sensor.get_current_frame()
        if reservation_value['in_contact'] == True or button_contact[gt_parts['Reservation Button']]:
            self.appliance_status["mode"] = "reservation"
        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start Button']]:
            self.appliance_status["process"] = 1
        cancel_value = self.cancel_sensor.get_current_frame()
        if cancel_value['in_contact'] == True or button_contact[gt_parts['Close/Cancel Button']]:
            self.appliance_status["process"] = 0

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Temperature Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times