
from typing import List, Tuple, Union
import itertools

_robot_ids = itertools.count(1)


class Robot:
    """
    Robot class to store and ID all new robots currently being tracked.

    Args:
        None
    """

    def __init__(self):
        self.uid = next(_robot_ids)  # stable id (robots get deleted from robot_list by index); used for z
        self.velocity_list = []  # stores bot velocities per frame
        self.acceleration_list = [] # stores bot acceleration per frame
        self.position_list = []  # stores bot positions per frame
        self.blur_list = []  # stores calculated blur values per frame (AKA z-value)
        self.z_list = []  # z from defocus (defocus_z), focus-knob units; NaN when no z calibration / not found
        self.z_frame_list = []  # frame each z was measured on (z runs in the background, lags a few frames)
        self.frame_list = []  # unused? stores frames
        self.area_list = []  # stores the cropped areas
        self.cropped_frame = []  # cropped section of a frame representing the bot
        self.avg_area = 0  # current average area of the bot in this frame
        self.trajectory = []  # track points from manual pathing
        self.times = []  #time step per frame in seconds
        self.crop_length = 40
        

    def add_area(self, area: float):
        self.area_list.append(area)

    def add_blur(self, blur: float):
        self.blur_list.append(blur)

    def add_z(self, z: float, z_frame=None):
        self.z_list.append(z)
        self.z_frame_list.append(z_frame)

    def add_velocity(self, velocity):
        self.velocity_list.append(velocity)

    def add_acceleration(self, acceleration):
        self.acceleration_list.append(acceleration)

    def add_position(self, position: List[float]):
        self.position_list.append(position)
    
    def add_frame(self, frame: int):
        self.frame_list.append(frame)

    def add_crop(self, crop: List[int]):
        self.cropped_frame.append(crop)

    def set_avg_area(self, avg_area: float):
        self.avg_area = avg_area

    def add_trajectory(self, traj):
        self.trajectory.append(traj)

    def add_time(self, time):
        self.times.append(time)

 
    

    def as_dict(self) -> dict:
        """
        Convert's the bot's current frame and position information into a
        readable dictionary

        Args:
            None

        Returns:
            dictionary of the bot's current position and frame information
        """
        mydict = {
            "Frame": self.frame_list,
            "Times": self.times,
            "Position": self.position_list,
            "Velocity": self.velocity_list,
            "Cropped Frame Dim": self.cropped_frame,
            "Area": self.area_list,
            "Blur": self.blur_list,
            "Z": self.z_list,
            "Z Frame": self.z_frame_list,
            "Avg Area": self.avg_area,
            "Trajectory": self.trajectory,
        }

        return mydict
