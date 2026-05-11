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
    "Basket":"part_01",
    "Light Roast Button":"part_02",
    "Time/Temp Button":"part_07",
    "Start/Pause Button":"part_06",
    "+ Button":"part_00",
    "- Button":"part_04",
    "Roast Chicken Wings Button":"part_08",
    "Barbecue Button":"part_09",
    "Toast Button":"part_10",
    "Seafood Button":"part_11",
    "Steak Button":"part_12",
    "Wanzi Button":"part_13",
    "Vegetable Button":"part_14",
    "Potato Button":"part_15",
    "Pizza Button":"part_16",
    "Pie Button":"part_17",
    "Chips Button":"part_18",
    "Dried Fruit Button":"part_19"
}

class model_status(mu.LightController,mu.ScreenController,mu.LogoController):
    min = 0
    sec = 0
    temp = 0
    timer = 0
    mark_bool = {}
    appliance_status = {
        "menu":0,
        "roast":0,
        "process":0,
        "setting":"time"
    }

    def set_marks(self):
        for i in range(1,13):
            if self.appliance_status["menu"] == i:
                screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_{str(12-i).zfill(2)}")
                screen_material.set_texture(f"model/013/textures/013_{str(i).zfill(2)}_Alb.jpg")
                screen_material.set_metallic_constant(0.8)
                screen_material.set_reflection_roughness(0.1)
                screen_material.set_project_uvw(False)
            else:
                screen_material = OmniPBR(prim_path = f"{self.prim_path}/Looks/ml_body_{str(12-i).zfill(2)}")
                screen_material.set_texture(f"model/013/textures/013_{str(i).zfill(2)}_Alb.png")
                screen_material.set_metallic_constant(0.8)
                screen_material.set_reflection_roughness(0.1)
                screen_material.set_project_uvw(False)


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.set_marks()
        self.number_str = "00:00"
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
        self.appliance_status['roast'] = 0
        self.appliance_status['process'] = 0
        self.appliance_status['setting'] = "time"

        self.roast_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_07/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.start_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_03/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.plus_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_04/Contact_Sensor",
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
        self.time_temp_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_1_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_08/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_2_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_09/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_3_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_10/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_4_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_11/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_5_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_12/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_6_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_13/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_7_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_14/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_8_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_15/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_9_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_16/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_10_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_17/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_11_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_18/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.menu_12_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_19/Contact_Sensor",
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
            if self.timer == 60:
                self.timer = 0
                if self.min == 0 and self.sec == 1:
                    self.appliance_status["process"] = 0 
                    self.sec = 0
                elif self.sec == 0:
                    self.min = self.min-1
                    self.sec = 59
                else :
                    self.sec = self.sec-1
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.mark_bool["Time"] = True
                self.update_screen()

        plus_value = self.plus_sensor.get_current_frame()
        if plus_value['in_contact'] == True or button_contact[gt_parts['+ Button']]:
            if self.appliance_status["setting"] == "time":
                if self.min != 60: 
                    self.min = self.min+1
                    self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                    self.update_screen()
            if self.appliance_status["setting"] == "temp":
                if self.temp != 200: 
                    self.temp = self.temp+10
                    self.number_str = str(self.temp)
                    self.update_screen()
        minor_value = self.minor_sensor.get_current_frame()
        if minor_value['in_contact'] == True or button_contact[gt_parts['- Button']]:
            if self.appliance_status["setting"] == "time":
                if self.min != 0: 
                    self.min = self.min-1
                    self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                    self.update_screen()
            if self.appliance_status["setting"] == "temp":
                if self.temp != 80: 
                    self.temp = self.temp-10
                    self.number_str = str(self.temp)
                    self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause Button']]:
            if self.appliance_status["process"] == 1:
                self.appliance_status["process"] = 0
            elif self.appliance_status["process"] == 0:
                self.appliance_status["process"] = 1
        self.inner_light()
        
        time_temp_value = self.time_temp_sensor.get_current_frame()
        if time_temp_value['in_contact'] == True or button_contact[gt_parts['Time/Temp Button']]:
            if self.appliance_status["setting"] == "time":
                self.appliance_status["setting"] == "temp"
                self.number_str = str(self.temp)
                self.mark_bool["Temp"] = True
                self.update_screen()
            elif self.appliance_status["setting"] == "temp":
                self.appliance_status["setting"] = "time"
                self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
                self.mark_bool["Time"] = True
                self.update_screen()
        roast_value = self.roast_sensor.get_current_frame()
        if roast_value['in_contact'] == True or button_contact[gt_parts['Light Roast Button']]:
            self.appliance_status["roast"] = (self.appliance_status["roast"]+1)%2
            self.mark_bool["Time"] = not self.mark_bool["Time"]
            self.update_screen()

        menu_1_value = self.menu_1_sensor.get_current_frame()
        if menu_1_value['in_contact'] == True or button_contact[gt_parts['Roast Chicken Wings Button']]:
            self.appliance_status["menu"] = 1
            self.min = 15
            self.temp = 180
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_2_value = self.menu_2_sensor.get_current_frame()
        if menu_2_value['in_contact'] == True or button_contact[gt_parts['Barbecue Button']]:
            self.appliance_status["menu"] = 2
            self.min = 15
            self.temp = 200
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_3_value = self.menu_3_sensor.get_current_frame()
        if menu_3_value['in_contact'] == True or button_contact[gt_parts['Toast Button']]:
            self.appliance_status["menu"] = 3
            self.min = 5
            self.temp = 200
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_4_value = self.menu_4_sensor.get_current_frame()
        if menu_4_value['in_contact'] == True or button_contact[gt_parts['Seafood Button']]:
            self.appliance_status["menu"] = 4
            self.min = 10
            self.temp = 180
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_5_value = self.menu_5_sensor.get_current_frame()
        if menu_5_value['in_contact'] == True or button_contact[gt_parts['Steak Button']]:
            self.appliance_status["menu"] = 5
            self.min = 10
            self.temp = 200
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_6_value = self.menu_6_sensor.get_current_frame()
        if menu_6_value['in_contact'] == True or button_contact[gt_parts['Wanzi Button']]:
            self.appliance_status["menu"] = 6
            self.min = 10
            self.temp = 180
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_7_value = self.menu_7_sensor.get_current_frame()
        if menu_7_value['in_contact'] == True or button_contact[gt_parts['Vegetable Button']]:
            self.appliance_status["menu"] = 7
            self.min = 10
            self.temp = 200
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_8_value = self.menu_8_sensor.get_current_frame()
        if menu_8_value['in_contact'] == True or button_contact[gt_parts['Potato Button']]:
            self.appliance_status["menu"] = 8
            self.min = 30
            self.temp = 200
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_9_value = self.menu_9_sensor.get_current_frame()
        if menu_9_value['in_contact'] == True or button_contact[gt_parts['Pizza Button']]:
            self.appliance_status["menu"] = 9
            self.min = 15
            self.temp = 170
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_10_value = self.menu_10_sensor.get_current_frame()
        if menu_10_value['in_contact'] == True or button_contact[gt_parts['Pie Button']]:
            self.appliance_status["menu"] = 10
            self.min = 12
            self.temp = 180
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_11_value = self.menu_11_sensor.get_current_frame()
        if menu_11_value['in_contact'] == True or button_contact[gt_parts['Chips Button']]:
            self.appliance_status["menu"] = 11
            self.min = 20
            self.temp = 180
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()
        menu_12_value = self.menu_12_sensor.get_current_frame()
        if menu_12_value['in_contact'] == True or button_contact[gt_parts['Dried Fruit Button']]:
            self.appliance_status["menu"] = 12
            self.min = 60
            self.temp = 100
            self.number_str = str(self.min).zfill(2) + ":" + str(self.sec).zfill(2)
            self.mark_bool["Time"] = True
            self.update_screen()
            self.set_marks()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Light Roast Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Time/Temp Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Start/Pause Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times