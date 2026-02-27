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
    "Basket":"part_08",
    "Start/Pause Button":"part_00",
    "Reservation Button":"part_03",
    "Flavor Button":"part_04",
    "Menu Button":"part_06",
    "Time/Temp Button":"part_02",
    "+ Button":"part_01",
    "- Button":"part_07"
}

class model_status(mu.LightController,mu.ScreenController,mu.LogoController):
    min = 1
    temp = 150
    timer =0
    mark_bool = {}

    def set_marks(self):
        for i in range(1,9):
            if self.appliance_status["menu"] == i:
                screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_0{i}")
                screen_material.set_texture(f"model/003/textures/003_0{i-1}_Alb.jpg")
                screen_material.set_metallic_constant(0.8)
                screen_material.set_reflection_roughness(0.1)
                screen_material.set_project_uvw(False)
            else:
                screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_0{i}")
                screen_material.set_texture(f"model/003/textures/003_0{i-1}_Alb.png")
                screen_material.set_metallic_constant(0.8)
                screen_material.set_reflection_roughness(0.1)
                screen_material.set_project_uvw(False)


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.set_marks()
        self.number_str = "00"
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.mark = {}
        self.screen_status.bg_color =(0,0,0)
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        self.mark_bool["Time"] = True
        self.update_screen()

        self.appliance_status['menu'] = 0
        self.appliance_status['flavor'] = 0
        self.appliance_status['process'] = 0
        self.appliance_status['setting'] = "time"

        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.flavor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.setting_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_02/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.minor_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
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
                if self.min == 1:
                    self.appliance_status["process"] = 0 
                    self.min = 0
                else :
                    self.min = self.min-1
                self.number_str = str(self.min)
                self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2

        self.inner_light()

        flavor_value = self.flavor_sensor.get_current_frame()
        if flavor_value['in_contact'] == True or button_contact[gt_parts['Flavor Button']]:
            self.appliance_status["flavor"] = (self.appliance_status["flavor"]+1)%2

        menu_value = self.menu_sensor.get_current_frame()
        if menu_value['in_contact'] == True or button_contact[gt_parts['Menu Button']]:
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%9
            self.set_marks()
            if self.appliance_status["menu"] ==1:
                self.min = 35
                self.temp = 200
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==2:
                self.min = 20
                self.temp = 180
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==3:
                self.min = 15
                self.temp = 180
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==4:
                self.min = 5
                self.temp = 100
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==5:
                self.min = 15
                self.temp = 200
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==6:
                self.min = 20
                self.temp = 180
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==7:
                self.min = 10
                self.temp = 180
                self.number_str = str(self.min)
            elif self.appliance_status["menu"] ==8:
                self.min = 40
                self.temp = 200
                self.number_str = str(self.min)
            self.update_screen()

        setting_value = self.setting_sensor.get_current_frame()
        if setting_value['in_contact'] == True or button_contact[gt_parts['Time/Temp Button']]:
            if self.appliance_status["setting"] == "time":
                self.appliance_status["setting"] = "temp"
                self.number_str = str(self.temp)
                self.mark_bool["Temp"] = True
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.appliance_status["setting"] = "time"
                self.number_str = str(self.min)
                self.mark_bool["Time"] = True
                self.update_screen()

        plus_value = self.plus_sensor.get_current_frame()
        if plus_value['in_contact'] == True or button_contact[gt_parts['+ Button']]:
            if self.appliance_status["setting"] == "time":
                if self.min != 60:
                    self.min = self.min+5
                    self.number_str = str(self.min)
                    self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                if self.temp != 240:
                    self.temp = self.temp+10
                    self.number_str = str(self.temp)
                    self.update_screen()

        minor_value = self.minor_sensor.get_current_frame()
        if minor_value['in_contact'] == True or button_contact[gt_parts['- Button']]:
            if self.appliance_status["setting"] == "time":
                if self.min != 1:
                    self.min = self.min-5
                    self.number_str = str(self.min)
                    self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                if self.temp != 60:
                    self.temp = self.temp-10
                    self.number_str = str(self.temp)
                    self.update_screen()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Menu Button']:
            return (gt_times-times)%9 == 0
        if part == gt_parts['Flavor Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Time/Temp Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Start/Pause Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times