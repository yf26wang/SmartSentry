from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from signal import signal, SIGINT
from sys import exit

import queue
import threading
import numpy
import cv2
import requests
import time

images = queue.PriorityQueue()
images2 = queue.PriorityQueue()

timestamp = time.time()

class Consumer(threading.Thread):
    def __init__(self, signal):
        threading.Thread.__init__(self)
        self.signal = signal
    
    def __str__(self):
        return "consumer"
    
    def exit(self):
        self.signal = False
    
    def run(self):
        window_name = 'stream'
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL) 
        print("consumer: started")
        cv2.resizeWindow(window_name, 1080, 720)
        old_image = None
        global timestamp
        frame_num = 0
        last_frame_num = -1
        count = 0
        while self.signal:
            try:
                if images.qsize() > 0 and images.queue[0][0] != last_frame_num + 1 and count < 10:
                    print(last_frame_num)
                    print(images.queue[0][0])
                    count+= 1
                    time.sleep(0.001)
                    continue
                tuple = images.get(True, 2)
                count = 0
                last_frame_num = tuple[0]
                # print(len(tuple[2]))
                # print("consumer: read data from images queue, length " + str(len(tuple[2])))
                nparr = numpy.frombuffer(tuple[2], numpy.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if(img is None):
                    print("Got invalid image of size " + str(len(tuple[2])))
                    continue
                gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                if old_image is None:
                    old_image = gray_img.copy().astype(float)
                    print("init")
                # check for first frame from camera
                    
                # if tuple[0] != 0 and frame_num == 0: 
                cv2.accumulateWeighted(gray_img, old_image,0.1)
                diff = cv2.subtract(gray_img.astype(float), old_image)
                # float, thresh = cv2.threshold(diff, 10, 255, cv2.THRESH_BINARY)
                    # # bright_pixels = numpy.sum(thresh == 255) / 255
                    # bright_pixels = cv2.countNonZero(thresh)
                    # (height, width) = thresh.shape
                    # all_pixels =  height * width
                    # # print(bright_pixels)
                    # # print(all_pixels)
                    # percent = bright_pixels/all_pixels
                    # if percent > 0.35:
                    #     frame_num = 50
                    #     timestamp = time.time()
                    #     print(percent)
                # old_image = gray_img.copy()
                cv2.imshow(window_name,diff)
                cv2.waitKey(1)
                if frame_num > 0:
                    print("put frame")
                    # images2.put(tuple)
                    frame_num -= 1
            except Exception as e:
                print(str(e))
                pass
            
class Consumer2(threading.Thread):
    def __init__(self, signal):
        threading.Thread.__init__(self)
        self.signal = signal
    
    def __str__(self):
        return "consumer2"
    
    def exit(self):
        self.signal = False
    
    def run(self):
        print("consumer2: started")
        url = "https://receive-image-vvjuxrz3lq-uc.a.run.app/"
        global timestamp
        while self.signal:
            try:
                struct = images2.get(True, 2)
                
                payload = struct[2]
                headers = {
                'folder': str(int(timestamp)),
                'frame-number' : "50",
                'Content-Type': 'image/jpeg'
                }

                response = requests.request("POST", url, headers=headers, data=payload)

                print(f"Image sent to firebase, folder= {timestamp} images2 queue size:", images2.qsize())
            except Exception as e:
                print(str(e))
                pass

class HttpHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    error_content_type = 'text/plain'
    error_message_format = "Error %(code)d: %(message)s"

    def do_GET(self):
        self.send_error(404, 'Not found')

    def do_POST(self):
        path, _ = self.parse_url()
        body = self.read_body()

        if path == '/send' and body and self.headers['Content-Type'] == "image/jpeg":
            images.put((int(self.headers['frame-number']), self.headers['folder'], body))
            self.write_response(200, "text/plain", "hello world")
        else:
            self.send_error(404, 'Not found')

    def parse_url(self):
        url_components = urlparse(self.path)
        return url_components.path, parse_qs(url_components.query)

    def read_body(self):
        try:
            content_length = int(self.headers['Content-Length'])
            return self.rfile.read(content_length)
        except Exception:
            return None

    def write_response(self, status_code, content_type, content):
        response = content.encode('utf-8')

        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def version_string(self):
        return "http server"

    def log_error(self, format, *args):
        pass

consumer = Consumer(True)
consumer2 = Consumer2(True)

def start_server(host, port):
    server_address = (host, port)
    httpd = ThreadingHTTPServer(server_address, HttpHandler)
    print(f"Server started on {host}:{port}")
    httpd.serve_forever()

def shutdown_handler(signum, frame):
    print('Shutting down server')
    consumer.exit()
    consumer2.exit()
    exit(0)

def main():
    signal(SIGINT, shutdown_handler)
    
    consumer.start()
    consumer2.start()
    start_server('0.0.0.0', 5000)


if __name__ == "__main__":
    main()