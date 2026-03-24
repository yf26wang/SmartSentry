# Importing flask module in the project is mandatory
# An object of Flask class is our WSGI application.
from flask import Flask, request
from werkzeug.serving import WSGIRequestHandler
import queue
import threading
import numpy
import cv2
import requests

# Flask constructor takes the name of 
# current module (__name__) as argument.
app = Flask(__name__)

# The route() function of the Flask class is a decorator, 
# which tells the application which URL should call 
# the associated function.

images = queue.Queue()
images2 = queue.Queue()
@app.route('/')
def hello_world():
    return 'Hello World'

@app.route('/send', methods = ['POST'])
def send():
    directory = request.headers.get("folder")
    
    video_frame_number = request.headers.get("frame-number")
    buf = request.get_data()
    # print(buf)
    images.put((directory, video_frame_number, buf))
    
    return "Hello World"

class Consumer(threading.Thread):
    def __init__(self, signal):
        threading.Thread.__init__(self)
        self.signal = signal
    
    def __str__(self):
        return "consumer"
    
    def signal(self):
        self.signal = False
    
    def run(self):
        window_name = 'stream'
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL) 
        print("consumer: started")
        cv2.resizeWindow(window_name, 1080, 720)
        
        while self.signal:
            tuple = images.get()
            
            # print(buf)
            # print("consumer: read data from images queue, length " + str(len(buf)))
            nparr = numpy.frombuffer(tuple[2], numpy.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if(img is None):
                print("Got invalid image of size " + str(len(tuple[2])))
                continue
            cv2.imshow(window_name,img)
            cv2.waitKey(1)
            # images2.put(tuple)
            
class Consumer2(threading.Thread):
    def __init__(self, signal):
        threading.Thread.__init__(self)
        self.signal = signal
    
    def __str__(self):
        return "consumer2"
    
    def signal(self):
        self.signal = False
    
    def run(self):
        print("consumer2: started")
        url = "https://receive-image-vvjuxrz3lq-uc.a.run.app/"
        while self.signal:
            struct = images2.get()
            
            payload = struct[2]
            headers = {
            'folder': struct[0],
            'frame-number' : struct[1],
            'Content-Type': 'image/jpeg'
            }

            response = requests.request("POST", url, headers=headers, data=payload)

            print("images2 size:", images2.qsize())


# main driver function
if __name__ == '__main__':

    # run() method of Flask class runs the application 
    # on the local development server.
    consumer = Consumer(True)
    consumer.start()
    # consumer2 = Consumer2(True)
    # consumer2.start()
    WSGIRequestHandler.protocol_version = "HTTP/1.1"
    app.run(host="0.0.0.0") # 0.0.0.0 for visible to public ips
    # app.run()