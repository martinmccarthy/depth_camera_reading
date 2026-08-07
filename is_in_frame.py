import numpy as np
import pyrealsense2 as rs
import time
import cv2

pipeline = rs.pipeline()
pipeline.start()

WIDTH = 640
HEIGHT = 480
RELATIVE_DISTANCE_THRESHOLD = 0.05
SUB_IMAGE_WEIGHT_X = 0.125
SUB_IMAGE_WEIGHT_Y = 0.5
SUB_IMAGE_THRESHOLD = SUB_IMAGE_WEIGHT_X*WIDTH*SUB_IMAGE_WEIGHT_Y*HEIGHT

try:
    while True:
        # Create a pipeline object. This object configures the streaming camera and owns it's handle
        frames = pipeline.wait_for_frames()
        depth = frames.get_depth_frame()
        color_frame = frames.get_color_frame()
        if not depth: continue

       
        # depth_image_binary = [0]*WIDTH*HEIGHT
        # for y in range(HEIGHT):
        #     for x in range(WIDTH):
        #         dist = depth.get_distance(x, y)
        #         dist /= 8.0

                
        #         if dist <= RELATIVE_DISTANCE_THRESHOLD:
        #             depth_image_binary[y*WIDTH + x] = 0
        #         else:
        #             depth_image_binary[y*WIDTH + x] = 1

        # depth_image = np.asanyarray(depth_image_binary).reshape(HEIGHT,WIDTH)
        depth_image = np.asanyarray(depth.get_data())
        color_image = np.asanyarray(color_frame.get_data())
        depth_colormap = cv2.applyColorMap(cv2.convertScaleAbs(depth_image, alpha=0.03), cv2.COLORMAP_JET)
        depth_colormap_dim = depth_colormap.shape
        color_colormap_dim = color_image.shape


        current_threshold = 0
        for y in range(HEIGHT):
            for x in range(WIDTH):
                dist = depth.get_distance(x, y)
                if dist <= RELATIVE_DISTANCE_THRESHOLD:

                    current_threshold += 1

        if current_threshold >= SUB_IMAGE_THRESHOLD:
            print("there's a snake in my boot")
        else:
            print("SHITE")

        time.sleep(0.05)
        if depth_colormap_dim != color_colormap_dim:
            resized_color_image = cv2.resize(color_image, dsize=(depth_colormap_dim[1], depth_colormap_dim[0]), interpolation=cv2.INTER_AREA)
            images = np.hstack((resized_color_image, depth_colormap))
        else:
            images = np.hstack((color_image, depth_colormap))

        cv2.namedWindow('RealSense', cv2.WINDOW_AUTOSIZE)
        cv2.imshow('RealSense', images)
        cv2.waitKey(1)

finally:
    pipeline.stop()