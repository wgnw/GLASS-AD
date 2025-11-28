import cv2
import numpy
width , height = 1920,1080

raw = numpy.fromfile("rawdata/1014_14_44_27_1.raw",dtype=numpy.uint8)
rawimg = raw.reshape((height,width,3))

cv2.imshow("rawimg",rawimg)
cv2.waitKey(0)
cv2.destroyAllWindows()
