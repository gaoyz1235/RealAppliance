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
    "Oven Door":"part_02",
    "Function Dial":"part_01",
    "TEMP/SHADE Button":"part_03",
    "TIME/SLICES Button":"part_06",
    "Decrease Button":"part_04",
    "Increase Button":"part_07",
    "START/STOP Button":"part_05"
}

class model_status(mu.ScreenController,mu.LightController):

    hour = 0
    min = 0
    timer = 0
    temp = 0
    ib = 0

    def update_screen(self):
        image = Image.open("model/056/textures/056_1_Alb.jpg")
        image_cache_path = "./cache_screen_036.jpg"
        draw = ImageDraw.Draw(image)
        draw.rectangle(self.screen_status.number, fill=self.screen_status.bg_color)
        draw.rectangle(self.screen_status.timer, fill=self.screen_status.bg_color)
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
        x = (self.screen_status.timer[2]-self.screen_status.timer[0])
        y = (self.screen_status.timer[3]-self.screen_status.timer[1])
        text = self.timer_str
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
        draw.text([self.screen_status.number[0],self.screen_status.number[1]],self.number_str,(255,255,255),font1)
        draw.text([self.screen_status.timer[0],self.screen_status.timer[1]],self.timer_str,(255,255,255),font2)
        image.save(image_cache_path)
        screen_material = OmniPBR(prim_path = self.screen_path)
        screen_material.set_texture(image_cache_path)
        screen_material.set_project_uvw(False)


    def __init__(self, articulation_prim,prim_path,screen_file = None):
        super().__init__(articulation_prim,prim_path)    
        self.screen_status.texture_path = screen_file['Texture']
        self.button_cache = np.zeros(5)
        self.screen_status.timer = []
        self.screen_status.bg_color= (64,64,66)
        self.timer_str = "000"
        self.number_str = "00:00"

        self.screen_path = f"{self.prim_path}/{screen_file['prim_name']}"
        self.screen_status.number = screen_file["Numbers"]
        self.screen_status.timer = screen_file["timer"]
        self.update_screen()

        self.appliance_status['setting'] = "time"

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

        if self.get_button_status(gt_parts['TEMP/SHADE Button']):
            if self.button_cache[0] == 0:
                self.appliance_status['setting'] = "temp"
            self.button_cache[0] = 1
        else:
            self.button_cache[0] = 0
        if self.get_button_status(gt_parts['TIME/SLICES Button']):
            if self.button_cache[1] == 0:
                self.appliance_status['setting'] = "time"
            self.button_cache[1] = 1
        else:
            self.button_cache[1] = 0
        if self.get_button_status(gt_parts['START/STOP Button']):
            if self.button_cache[2] == 0:
                self.appliance_status["process"] = (self.appliance_status["process"]+1)%2
            self.button_cache[2] = 1
        else:
            self.button_cache[2] = 0

        self.inner_light()

        if self.get_button_status(gt_parts['Increase Button']):
            if self.button_cache[3] == 0:
                if self.appliance_status["setting"] == "time":
                    self.min = self.min+5
                    if self.min >= 60:
                        self.hour = self.hour+1
                        self.min = self.min-60
                    self.number_str = str(self.hour).zfill(1) + ":" + str(self.min).zfill(2)
                    self.update_screen()
                elif self.appliance_status["setting"] == "temp":
                    self.temp = self.temp+5
                    self.timer_str = str(self.temp)
                    self.update_screen()
            self.button_cache[3] = 1
        else:
            self.button_cache[3] = 0
        if self.get_button_status(gt_parts['Decrease Button']):
            if self.button_cache[4] == 0:
                if self.appliance_status["setting"] == "time":
                    self.min = self.min-5
                    if self.min < 0:
                        self.hour = self.hour-1
                        self.min = self.min+60
                    self.number_str = str(self.hour).zfill(1) + ":" + str(self.min).zfill(2)
                    self.update_screen()
                elif self.appliance_status["setting"] == "temp":
                    self.temp = self.temp-5
                    self.timer_str = str(self.temp)
                    self.update_screen()
            self.button_cache[4] = 1
        else:
            self.button_cache[4] = 0

    def evaluation(self,part,gt_times,times):
        if part == gt_parts['START/STOP Button']:
            return (gt_times-times)%2 == 0
        else:
            return gt_times == times