import cv2
from PIL import Image 
import numpy as np
import pyautogui
from time import sleep
  

img_location = input("Enter image location: ")
pyautogui.PAUSE = 0.000001

colour_coordinate = [(762,60),(828,60),(850,60),(872,60),(894,60),(916,60),(938,60),(762,85)] #index rep colour number
rectangle_coord = (440,65)
bucket_coord = (267,70)
pencil_coord = (243,70)


def draw_runs(img_array, colour):
	for i, row in enumerate(img_array):
		mask = row == colour
		transitions = np.diff(np.pad(mask.astype(np.int8), (1, 1)))
		starts = np.flatnonzero(transitions == 1)
		ends = np.flatnonzero(transitions == -1) - 1

		for start, end in zip(starts, ends):
			y = 300 + i
			x_start = 300 + start
			if start == end:
				pyautogui.moveTo(x_start, y)
				pyautogui.click()
			else:
				pyautogui.moveTo(x_start, y)
				pyautogui.mouseDown()
				pyautogui.moveTo(300 + end, y)
				pyautogui.mouseUp()


def draw_colour_regions(img_array, colour):
	mask = np.ascontiguousarray(img_array == colour, dtype=np.uint8)
	_, labels = cv2.connectedComponents(mask, connectivity=4)
	component_labels, first_pixels = np.unique(labels, return_index=True)

	for label, pixel in zip(component_labels, first_pixels):
		if label != 0:
			y, x = divmod(int(pixel), img_array.shape[1])
			pyautogui.click(300 + x, 300 + y)


def pencil_sketch(img_location, fast_mode=False):

	img = Image.open(img_location)

	tx,ty = img.size
	if ty>tx:
		size = ((100*ty)//tx,100)
	else:
		size = (300,(300*ty)//tx)
	if fast_mode:
		size = (max(1, size[0]//2), max(1, size[1]//2))
	img = img.resize(size)
		
		

	img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
	gray_image = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) 
	inverted_gray_image = 255 - gray_image
	blurred_img = cv2.GaussianBlur(inverted_gray_image, (21,21),0) 
	inverted_blurred_img = 255 - blurred_img
	sketch = cv2.divide(gray_image, inverted_blurred_img, scale = 256.0)

	img = Image.fromarray(sketch)
	
	img = img.convert('P', palette=Image.ADAPTIVE, colors=2,dither=Image.FLOYDSTEINBERG)
	
	img_array = np.array(img)
	return img, img_array


def draw_bw(img_array):
	pyautogui.moveTo(colour_coordinate[0])
	pyautogui.click()
	pyautogui.click(pencil_coord)
	draw_runs(img_array, 1)


def colour_sketch(img_location, fast_mode=False):

	img = Image.open(img_location)
	width, height = img.size
	size = ((300*width)//height,300)
	if fast_mode:
		size = (max(1, size[0]//2), max(1, size[1]//2))
	p_img = Image.new('P', size)
	img = img.resize(size)
	
	pall = [0,0,0,237,28,36,255,127,39,255,242,0,39,177,76,0,162,232,63,72,204,255,255,255]#[227, 217, 210, 215, 190, 172, 176, 120, 85, 118, 64, 36]
	p_img.putpalette(pall * 32)

	conv = img.quantize(palette=p_img, dither=Image.FLOYDSTEINBERG)
	return conv,np.array(conv)


def draw_colour(img_array):
	color_counts = np.bincount(img_array.ravel(), minlength=len(colour_coordinate))
	prominent = int(color_counts.argmax())
	pyautogui.moveTo(colour_coordinate[prominent])
	pyautogui.click()
	pyautogui.click(rectangle_coord)
	pyautogui.moveTo(300,300)
	pyautogui.dragTo(300+len(img_array[0]),300+len(img_array))
	pyautogui.click(bucket_coord)
	pyautogui.moveTo(300+(len(img_array[0])//2),300+(len(img_array)//2))
	pyautogui.click()

	
	for color, count in enumerate(color_counts):
		if color == prominent or count == 0:
			continue
		pyautogui.moveTo(colour_coordinate[color])
		pyautogui.click()
		draw_colour_regions(img_array, color)


choice = input("Colour(c) or Pencil(p)?")
fast_mode = input("Use half-resolution fast mode? (y/n): ").lower() == 'y'
if choice=="c":
	test,img_array = colour_sketch(img_location, fast_mode)
	test.show()
	print(test.size)
	ans = input("Draw?(y/n): ")
	if ans=='y':
		sleep(5)
		draw_colour(img_array)
elif choice=="p":
	test,img_array = pencil_sketch(img_location, fast_mode)
	test.show()
	print(test.size)
	ans = input("Draw?(y/n): ")
	if ans=='y':
		sleep(5)
		draw_bw(img_array)


else:
	pass

