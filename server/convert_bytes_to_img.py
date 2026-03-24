import re
outputImg = open("img.jpg", 'wb')

with open("img.txt") as f:
    input = f.read()
    imgBytes = re.split(r'\n|,', input)

print(imgBytes)

i = 0
for imgByte in imgBytes:
    if len(imgByte) > 0:
        num = (int(imgByte, 16))
        # print(num)
        if i == 20:
            num = num ^ 0x01
            # if imgByte == "0xFE":
            #     print(imgByte)
            #     print(num)
        byte = num.to_bytes(1, "little")
        outputImg.write(byte)
    
    i+=1
outputImg.close()