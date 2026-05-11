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
    "Pan":"part_07",
    "Temperature Knob":"part_05",
    "Time Knob":"part_03",
    "Shake Remind Button":"part_00",
    "Leftward function selection Button":"part_01",
    "Rightward function selection Button":"part_06",
    "Start/Pause/Standby Button":"part_02"
}

class model_status(mu.ScreenController,mu.LightController):

    hour = 0
    min = 0
    timer = 0
    temp = 0
    time_degree = 0
    temp_degree = 0

    def update_screen(self):
        image = Image.open("model/036/textures/036_1_Alb.jpg")
        image_cache_path = "./cache_screen_036.jpg"
        draw = ImageDraw.Draw(image)
        for item in self.mark_bool.keys():
            if not self.mark_bool[item]:
                draw.rectangle(self.screen_status.mark[item], fill=self.screen_status.bg_color)
        draw.rectangle(self.screen_status.number, fill=self.screen_status.bg_color)
        draw.rectangle(self.screen_status.temp, fill=self.screen_status.bg_color)
        x = (self.screen_status.number[2]-self.screen_status.number[0])
        y = (self.screen_status.number[3]-self.screen_status.number[1])
        text = self.number_str
        size = 20
        for i in range(20,400,10):
            size = i
            font = ImageFont.truetype("arial.ttf", size)
            bbox = draw.textbbox((0, 0), text, font=font)
            left, top, right, bottom = bbox
            text_width = right - left
            text_height = bottom - top
            if text_width > x or text_height > y:
                size = size-20
                break
        font1 = ImageFont.truetype("arial.ttf", size)
        x = (self.screen_status.temp[2]-self.screen_status.temp[0])
        y = (self.screen_status.temp[3]-self.screen_status.temp[1])
        text = self.temp_str
        size = 20
        for i in range(20,400,10):
            size = i
            font = ImageFont.truetype("arial.ttf", size)
            bbox = draw.textbbox((0, 0), text, font=font)
            left, top, right, bottom = bbox
            text_width = right - left
            text_height = bottom - top
            if text_width > x or text_height > y:
                size = size-20
                break
        font2 = ImageFont.truetype("arial.ttf", size)
        draw.text([self.screen_status.number[0],self.screen_status.number[1]],self.number_str,(0,0,0),font1)
        draw.text([self.screen_status.temp[0],self.screen_status.temp[1]],self.temp_str,(0,0,0),font2)
        image.save(image_cache_path)
        screen_material = OmniPBR(prim_path = self.screen_path)
        screen_material.set_texture(image_cache_path)
        screen_material.set_project_uvw(False)


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)
        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.temp = screen_file["Temp"]
        self.screen_status.bg_color= (255,255,255)
        self.screen_status.mark = {}
        self.mark_bool = {}
        for item in screen_file["Marks"].keys():
            self.mark_bool[item] = False
            self.screen_status.mark[item] = screen_file["Marks"][item]
        self.mark_bool["Pause"] = True
        self.mark_bool["Menu0"] = True
        self.number_str = "00:00"
        self.temp_str = "000"
        self.update_screen()

        self.time_degree = self.get_joint_status(gt_parts['Time Knob'])
        self.temp_degree = self.get_joint_status(gt_parts['Temperature Knob'])
        self.appliance_status['process'] = 0
        self.appliance_status['remind'] = 0
        self.appliance_status['menu'] = 0
        self.right_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_06/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.left_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_01/Contact_Sensor",
            name="Contact_Sensor",
            frequency=120,
            translation=np.array([0, 0, 0]),
            min_threshold=0.0001,
            max_threshold=10000000,
            radius=-0.5
        )
        self.remind_sensor = ContactSensor(
            prim_path=f"{self.prim_path}/part_00/Contact_Sensor",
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

        if abs(self.get_joint_status(gt_parts['Time Knob'])-self.time_degree) > 0.08726646:
            self.time_degree = self.get_joint_status(gt_parts['Time Knob'])
            self.min += 1
            self.hour += int(self.min/60)
            self.min = self.min%60
            self.number_str = str(self.hour).zfill(2) + ":" + str(self.min).zfill(2)
            self.update_screen()

        if abs(self.get_joint_status(gt_parts['Temperature Knob'])-self.temp_degree) > 0.01745329:
            self.temp_degree = self.get_joint_status(gt_parts['Temperature Knob'])
            self.temp += 1
            self.temp_str = str(self.temp).zfill(3)
            self.update_screen()


        right_value = self.right_sensor.get_current_frame()
        if right_value['in_contact'] == True or button_contact[gt_parts['Rightward function selection Button']]:
            self.mark_bool[f"Menu{self.appliance_status['menu']}"] = False
            self.appliance_status["menu"] = (self.appliance_status["menu"]+1)%8
            self.mark_bool[f"Menu{self.appliance_status['menu']}"] = True
            self.update_screen()

        left_value = self.left_sensor.get_current_frame()
        if left_value['in_contact'] == True or button_contact[gt_parts['Leftward function selection Button']]:
            self.mark_bool[f"Menu{self.appliance_status['menu']}"] = False
            self.appliance_status["menu"] = (self.appliance_status["menu"]-1)%8
            self.mark_bool[f"Menu{self.appliance_status['menu']}"] = True
            self.update_screen()

        remind_value = self.remind_sensor.get_current_frame()
        if remind_value['in_contact'] == True or button_contact[gt_parts['Shake Remind Button']]:
            self.appliance_status["remind"] = (self.appliance_status["remind"]+1)%2
            self.mark_bool["Remind"] = not self.mark_bool["Remind"]
            self.update_screen()

        start_value = self.start_sensor.get_current_frame()
        if start_value['in_contact'] == True or button_contact[gt_parts['Start/Pause/Standby Button']]:
            self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
            self.mark_bool["Pause"] = not self.mark_bool["Pause"]
            self.update_screen()

        self.inner_light()

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['Start/Pause/Standby Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Shake Remind Button']:
            return (gt_times-times)%2 == 0
        if part == gt_parts['Rightward function selection Button']:
            return (gt_times-times)%8 == 0
        if part == gt_parts['Leftward function selection Button']:
            return (gt_times-times)%8 == 0
        else:
            return gt_times == times