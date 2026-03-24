# SmartSentry

## Project Overview

The growing demand for enhanced home security has led to the proliferation of smart security cameras. However, these systems often flood users with unnecessary notifications from any detected motion, leading to frustration, notification fatigue, and decreased effectiveness. This highlights a need for a more intelligent security system that leverages multiple data inputs for improved accuracy and reliability. SmartSentry addresses this by harnessing sensor fusion, combining image and infrared (IR) data, and employing adaptive learning to distinguish between familiar and unfamiliar individuals. In order to deliver precise and reliable alerts, SmartSentry uses a 2-level structure to run both a preliminary motion-detection algorithm on the camera and a machine learning model in the backend. By asynchronously transmitting only motion frames, the system also significantly reduces transmission costs. Furthermore, SmartSentry ensures privacy by exclusively training on data from the agreed users, without utilizing data from strangers. The main advantage of SmartSentry over existing alternatives is its multi-level detection and continuous learning approach, which allows for ongoing adjustments and improvements in identification accuracy. This comprehensive approach effectively addresses existing solutions' shortcomings, providing users with a robust, dependable and energy-efficient home security system.

## Design
![alt text](https://github.com/yf26wang/SmartSentry/blob/main/fydp_block_diagram.png "Block Diagram")

### Organization
 - embedded C code for ZYNQ
 - embedded C code for ESP-32
 - python server code for local server
 - python code for model training and making predictions

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/JJstin/SmartSentry.git
   ```
2. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
