

"""
This is a script for converting a gif into a frame list for better compatibilty with python arcade.
Run using "python gif_to_frame.py gifFilname fileLabel"

gifFilename: file name of gif
fileLabel: what you would like each frame to be named (frame number will be added as well) 
ex. blinky -> blinky_frame1.png
folder: name of the folder where you'd like the frames to go

NOTE: make sure the gif is in the images folder
"""
import sys
from PIL import Image, ImageSequence


file_name = sys.argv[1]
file_label = sys.argv[2]
folder = sys.argv[3]

gif = Image.open("images/" + file_name)

frames = []
frame_num = 0
for frame in ImageSequence.Iterator(gif):
    frame.save(f"images/{folder}/{file_label}_frame{frame_num}.png", "PNG")
    frame_num += 1
