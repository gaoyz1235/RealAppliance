import omni
from PIL import Image ,ImageDraw, ImageFont
from pxr import UsdLux
from isaacsim.core.prims import Articulation
from isaacsim.storage.native import get_assets_root_path
from isaacsim.core.api.materials import OmniPBR
from omni.isaac.sensor import ContactSensor
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mech_utils_class as mu
from pxr import Gf, UsdGeom
import math

class BasicController:
    def __init__(self,articulation_prim,prim_path):
        self.articulation_prim = articulation_prim
        self.prim_path = prim_path
        self.appliance_status = {}

    def set_joint_status(self,pos,part):
        index = self.articulation_prim.get_dof_index(part)
        self.articulation_prim.set_joint_positions(pos,[0],[index])

    def get_joint_status(self,part):
        index = self.articulation_prim.get_dof_index(part)
        return self.articulation_prim.get_joint_positions()[0][index]

    def get_button_status(self,part):
        index = self.articulation_prim.get_dof_index(part)
        current_pos = self.articulation_prim.get_joint_positions()[0][index]
        tot_pos = abs(self.articulation_prim.get_dof_limits()[0][index][1] - self.articulation_prim.get_dof_limits()[0][index][0])
        result = (abs(current_pos) >= 0.25*tot_pos)
        return result
    
    def get_limit_direction(self,part):
        index = self.articulation_prim.get_dof_index(part)
        return abs(self.articulation_prim.get_dof_limits()[0][index][1]) < abs(self.articulation_prim.get_dof_limits()[0][index][0])
    
class CountdownController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['process'] = 0

    def knob_countdown(self,knob_part,rad_per_frame=0.00002182):
        knob_status = self.get_joint_status(knob_part)
        if not self.get_limit_direction(knob_part):
            if(knob_status > 0.001):
                self.set_joint_status(knob_status - rad_per_frame,knob_part)
                self.appliance_status['process'] = 1
            else:
                self.appliance_status['process'] = 0
        else:
            if(knob_status < -0.001):
                self.set_joint_status(knob_status + rad_per_frame*100,knob_part)
                self.appliance_status['process'] = 1
                
            else:
                self.appliance_status['process'] = 0

class LightController(BasicController):
    def __init__(self, articulation_prim,prim_path="/World"):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['light'] = 0
        self.appliance_status['process'] = 0
        self.stage = omni.usd.get_context().get_stage()

    def inner_light(self):
        light_prim = self.stage.GetPrimAtPath(f'{self.prim_path}/InnerLight')
        if light_prim.IsValid():
            light_api = UsdLux.RectLight.Get(self.stage, f'{self.prim_path}/InnerLight')
            if self.appliance_status['process'] == 0:
                light_api.GetIntensityAttr().Set(0.0)
            elif self.appliance_status['process'] == 1:
                light_api.GetIntensityAttr().Set(100000.0)

    def control_light(self):
        light_prim = self.stage.GetPrimAtPath(f'{self.prim_path}/InnerLight')
        if light_prim.IsValid():
            light_api = UsdLux.RectLight.Get(self.stage, f'{self.prim_path}/InnerLight')
            if self.appliance_status['light'] == 0:
                light_api.GetIntensityAttr().Set(0.0)
            elif self.appliance_status['light'] == 1:
                light_api.GetIntensityAttr().Set(100000.0)

class LockController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['lock'] = 1

    def lock_part(self,lock_part):
        index = self.articulation_prim.get_dof_index(lock_part)
        if self.appliance_status['lock'] == 1:
            self.articulation_prim.set_max_joint_velocities(0,[0],[index])
        if self.appliance_status['lock'] == 0:
            self.articulation_prim.set_max_joint_velocities(1000000,[0],[index])

class MagnificentController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)

    def magnificent_close(self,close_part):
        if abs(self.get_joint_status(close_part)) < 0.05:
            self.set_joint_status(0,close_part)

class OpenDoorController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.temp_door_move = 0
        self.appliance_status["door"] = 0

    def move_joint_status(self,target_pos, part,  duration=1.0, resolution=0.01):
        index = self.articulation_prim.get_dof_index(part)
        current_pos = self.articulation_prim.get_joint_positions()[0][index]
        
        delta_pos = target_pos - current_pos
        steps = int(duration / resolution)
        
        progress = self.temp_door_move / steps
        current_target = current_pos + progress * delta_pos
        
        self.articulation_prim.set_joint_positions([current_target], [0], [index])

    def open_door_with_button(self,door_part,button_part):
        if abs(self.get_joint_status(door_part)) < 0.01:
            self.appliance_status["door"] = 0
        if self.get_button_status(button_part):
            if self.appliance_status["door"] == 0:
                self.appliance_status["door"] = 1

        if self.get_limit_direction(door_part):
            if self.appliance_status["door"] == 1:
                self.move_joint_status(-1.6,door_part)
                self.temp_door_move+=1
                if self.temp_door_move == 100:
                    self.appliance_status["door"] =2
                    self.temp_door_move = 0
        else:
            if self.appliance_status["door"] == 1:
                self.move_joint_status(1.6,door_part)
                self.temp_door_move+=1
                if self.temp_door_move == 100:
                    self.appliance_status["door"] =2
                    self.temp_door_move = 0

class InnerSpringController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.temp_lever_move = 0
        self.appliance_status["lever"] = 0 

    def move_joint_status(self,target_pos, part,  duration=1.0, resolution=0.01):
        index = self.articulation_prim.get_dof_index(part)
        current_pos = self.articulation_prim.get_joint_positions()[0][index]
        
        delta_pos = target_pos - current_pos
        steps = int(duration / resolution)
        
        progress = self.temp_lever_move / steps
        current_target = current_pos + progress * delta_pos
        
        self.articulation_prim.set_joint_positions([current_target], [0], [index])

    def pop_lever_with_button(self,lever_part,button_part):
        if self.get_limit_direction(lever_part):
            if abs(self.get_joint_status(lever_part)) < 0.001:
                self.appliance_status["lever"] = 0
        else:
            if abs(self.get_joint_status(lever_part)-0.01) < 0.001:
                self.appliance_status["lever"] = 0
        if self.get_button_status(button_part):
            if self.appliance_status["lever"] == 0:
                self.appliance_status["lever"] = 1
        if self.appliance_status["lever"] == 1:
            if self.get_limit_direction(lever_part):
                self.move_joint_status(0.1,lever_part)
            else:
                self.move_joint_status(0,lever_part)
            self.temp_lever_move+=1
            if self.temp_lever_move == 100:
                self.appliance_status["lever"] =2
                self.temp_lever_move = 0

class BlenderController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status["mode"] = "off"

    def blender_button(self,off_part,button_parts):
        for button in button_parts:
            if self.get_button_status(button):
                self.appliance_status["mode"] = button
            if self.appliance_status["mode"] == button:
                self.set_joint_status(-0.2,button)
            else:
                self.set_joint_status(0,button)

        if self.get_button_status(off_part):
            self.appliance_status["mode"] = "off"
        if self.appliance_status["mode"] == "off":
            for button in button_parts:
                self.set_joint_status(0,button)

class MotorController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status['process'] = 0

    def motor_plate(self,motor_part):
        if self.appliance_status['process'] == 1:
            knob_status = self.get_joint_status(motor_part)
            self.set_joint_status(knob_status + 0.01,motor_part)

class ScreenController(BasicController):
    class screen_status:
        number = []
        bg_color= (100,100,100)
        texture_path = ""

    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.screen_path = ""
        self.number_str = ""

    def update_screen(self):
        image = Image.open(self.screen_status.texture_path)
        image_cache_path = "./cache_screen.jpg"
        draw = ImageDraw.Draw(image)
        
        if 'power' in self.appliance_status.keys():
            if(self.appliance_status['power'] == 0):
                width, height = image.size
                mode = image.mode
                new_img = Image.new(mode, (width, height))
                draw = ImageDraw.Draw(new_img)
                draw.rectangle([0, 0, width, height], fill='black')
                new_img.save(image_cache_path)
                screen_material = OmniPBR(prim_path = self.screen_path)
                screen_material.set_texture(image_cache_path)
                screen_material.set_project_uvw(False)
                return
            
        if hasattr(self,'mark_bool'):
            for item in self.mark_bool.keys():
                if not self.mark_bool[item]:
                    draw.rectangle(self.screen_status.mark[item], fill=self.screen_status.bg_color)

        if type(self.screen_status.bg_color) == tuple:
            r,g,b = self.screen_status.bg_color
            font_color = '#000000' if 0.299 * r + 0.587 * g + 0.114 * b > 128 else '#FFFFFF'
        else:
            font_color = '#000000' if self.screen_status.bg_color > 128 else '#FFFFFF'

        draw.rectangle(self.screen_status.number, fill=self.screen_status.bg_color)
        x = (self.screen_status.number[2]-self.screen_status.number[0])
        y = (self.screen_status.number[3]-self.screen_status.number[1])
        text = self.number_str
        size = 20
        for i in range(20,400,10):
            size = i
            font = ImageFont.truetype("DS-DIGIT-4.ttf", size)
            bbox = draw.textbbox((0, 0), text, font=font)
            left, top, right, bottom = bbox
            text_width = right - left
            text_height = bottom - top
            if text_width > x or text_height > y:
                size = size-39
                break
        font = ImageFont.truetype("DS-DIGIT-4.ttf", size)
        
        draw.text([self.screen_status.number[0],self.screen_status.number[1]],self.number_str,font_color,font)
        image.save(image_cache_path)
        screen_material = OmniPBR(prim_path = self.screen_path)
        screen_material.set_texture(image_cache_path)
        screen_material.set_project_uvw(False)

class LogoController(BasicController):
    def __init__(self, articulation_prim,prim_path):
        super().__init__(articulation_prim,prim_path)
        self.appliance_status["menu"] = 0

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