import socket
import threading

import queue

# import matplotlib.pyplot as plt
# import matplotlib.image as mpimg

import io

import cv2
import numpy

import time

import signal
import sys

url_image = "https://on-request-example-vvjuxrz3lq-uc.a.run.app/"
url_complete = "https://us-central1-wifi-kill-9003f.cloudfunctions.net/signalComplete"

#Variables for holding information about connections
connections = []
total_connections = 0

images = queue.Queue()

# byte = b''
# print(byte)
# print(not byte)
# exit()

count = -1
directory_name = ""

def key_pressed1(e):
    global count
    global directory_name
    count = 100
    directory_name = "yifei"

def key_pressed2(e):
    global count
    global directory_name
    count = 100
    directory_name = "xavier"
    
def key_pressed3(e):
    global count
    global directory_name
    count = 100
    directory_name = f"camera0/{int(time.time())}"

# keyboard.on_press_key("s", key_pressed1)
# keyboard.on_press_key("d", key_pressed2)
# keyboard.on_press_key("p", key_pressed3)

#Client class, new instance created for each connected client
#Each instance has the socket and address that is associated with items
#Along with an assigned ID and a name chosen by the client
class Client(threading.Thread):
    def __init__(self, socket, address, id, name, signal):
        threading.Thread.__init__(self)
        self.socket = socket
        self.address = address
        self.id = id
        self.name = name
        self.signal = signal
    
    def __str__(self):
        return str(self.id) + " " + str(self.address)
    
    #Attempt to get data from client
    #If unable to, assume client has disconnected and remove him from server data
    #If able to and we get data back, print it in the server and send it back to every
    #client aside from the client that has sent it
    #.decode is used to convert the byte data into a printable string
    def run(self):
        endian = 'little' # camera sends little
        while self.signal:
            buf = self.recvall(4)
            if(buf is None):
                self.close()
                break
            
            image_size = int.from_bytes(buf,endian)
            # print(buf)
            # print(image_size)
            buf = self.recvall(image_size)
            if(buf is None):
                self.close()
                break
            # print(buf)
            
            # print("image with len: " + str(len(buf)) + " put in buffer, there are " + str(images.qsize()) + " in the buffer")
            images.put(buf)
                
    def recvall(self, n):
        data = bytearray()
        while n > 0:
            packet = self.socket.recv(n)
            if(not packet):
                return None
            data.extend(packet)
            n = n - len(packet)
        return data
            
    def close(self):
        print("Client " + str(self.address) + " has disconnected")
        self.signal = False
        connections.remove(self)
        self.socket.close()

class Consumer(threading.Thread):
    def __init__(self, signal):
        threading.Thread.__init__(self)
        self.signal = signal
    
    def __str__(self):
        return "consumer"
    
    def exit(self):
        self.signal = False
    
    def run(self):
        global count
        global directory_name
        window_name = 'stream'
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL) 
        print("consumer: started")
        # cv2.resizeWindow(window_name, 600, 800)
        while self.signal:
            # try:
            buf = images.get()
            # except:
              # continue
            try:
              print("consumer: read data from images queue, length " + str(len(buf)))
            
              if((buf[0] == int(0xff)) and (buf[1]== int(0xD8)) and (buf[2] == int(0xFF))):
                nparr = numpy.frombuffer(buf, numpy.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
              else:
                if(len(buf) == 320*240):
                    rows = 240
                    cols = 320
                elif(len(buf) == 480*640):
                    rows = 480
                    cols = 640
                elif(len(buf) == 800*600):
                    rows = 600
                    cols = 800
                elif(len(buf) == 1280*720):
                    rows = 720
                    cols = 1280
                nparr = numpy.frombuffer(buf, dtype=numpy.uint8, count=rows*cols)
                img = nparr.reshape((rows,cols))

                

              if(img is None):
                  print("Got invalid image of size " + str(len(buf)))
                  continue
              cv2.imshow(window_name,img)
              cv2.waitKey(1)
            except Exception as e:
                print(str(e))              

#Wait for new connections
def newConnections(socket):
    while True:
        sock, address = socket.accept()
        global total_connections
        connections.append(Client(sock, address, total_connections, "Name", True))
        connections[len(connections) - 1].start()
        print("New connection at ID " + str(connections[len(connections) - 1]))
        print("Address: " + str(address))
        total_connections += 1

consumer = Consumer(True)
def shutdown(signum, frame):
    print("shutdown")
    consumer.exit()
    sys.exit(0)

def main():
    #Get host and port
    host = "192.168.1.100"
    # host = "127.0.0.1"
    port = 12345
    signal.signal(signal.SIGINT, shutdown)
    #Create new server socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((host, port))
    sock.listen(5)
    print("Listening on: " + host + ":" + str(port))
    
    #Create new thread to wait for connections
    newConnectionsThread = threading.Thread(target = newConnections, args = (sock,))
    newConnectionsThread.start()
    print("Starting consumer")
    
    consumer.start()
    
main()