# Bebop Image Bridge ROS2 Package

## 1. The Problem: Bridging ROS1 and ROS2

This package addresses a common challenge in robotics: integrating systems that use different versions of ROS. Specifically, the `bebop_autonomy` driver for the Parrot Bebop drone runs on ROS1 Melodic, while the host system for this project runs on ROS2 Jazzy.

A direct `ros1_bridge` is not always feasible due to operating system or dependency incompatibilities. This package provides a lightweight, alternative solution for streaming image data from the ROS1 environment to the ROS2 environment without a full bridge.

## 2. The Solution: MJPEG Streaming

The chosen solution is to use a web-based video streaming protocol, MJPEG (Motion JPEG), as an intermediate format. This decouples the ROS1 and ROS2 systems, requiring only a standard network connection between them.

The data pipeline is as follows:

1.  **ROS1 (`bebop_autonomy` container):**
    *   The drone's camera driver publishes raw images to the `/bebop/image_raw` ROS1 topic.
    *   The `web_video_server` node subscribes to this topic and creates an MJPEG stream, making it available over HTTP on port `8088`.

2.  **ROS2 (`bebop_image_bridge` node on host):**
    *   The `mjpeg_bridge` node in this package connects to the MJPEG HTTP stream.
    *   It receives the JPEG frames, packages them into `sensor_msgs/CompressedImage` messages, and republishes them onto the `/bebop2/image/compressed` ROS2 topic.

This approach is efficient because it avoids decoding and re-encoding the video stream. The JPEG data from the stream is passed directly into the ROS2 message.

## 3. The `mjpeg_bridge` Node

This is the primary node in the package.

### Internal Workings

*   **Initialization:** Upon starting, the node initializes a connection to the MJPEG stream URL using OpenCV's `VideoCapture` class.
*   **Timer Loop:** A fast-running timer (`0.0` period) continuously attempts to read a new frame from the stream.
*   **Frame Processing:**
    1.  `cv2.VideoCapture.read()` retrieves a frame. OpenCV handles the MJPEG decoding, providing a raw BGR image.
    2.  To create a `CompressedImage` message, the raw frame is immediately re-encoded back into a JPEG format using `cv2.imencode`. This is a computationally cheap operation.
    3.  The encoded JPEG data is then placed into a `sensor_msgs/CompressedImage` message, stamped with the current time, and published.
*   **Error Handling:** The node includes checks to ensure the MJPEG stream is accessible and will log warnings if frames cannot be received or encoded.

### Topics

*   **Subscribed URL:** `http://122.0.0.1:8088/stream?topic=/bebop/image_raw&type=ros_compressed`
*   **Published Topic:** `/bebop2/image/compressed` (`sensor_msgs/CompressedImage`)

## 4. Usage

This package is intended to be used as part of the `bebop2_ros2` workspace.

1.  **Build the Workspace:**
    ```bash
    cd /path/to/your/bebop2_ros2_ws
    colcon build
    ```

2.  **Run the Node:**
    Ensure the ROS1 container is running and publishing the MJPEG stream. Then, in a new terminal, source the workspace and run the node:
    ```bash
    source /path/to/your/bebop2_ros2_ws/install/setup.bash
    ros2 run bebop_image_bridge mjpeg_bridge