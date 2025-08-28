import cv2
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

URL = 'http://127.0.0.1:8088/stream?topic=/bebop/image_raw'
OUT_TOPIC = '/bebop2/image_raw'

class MjpegBridge(Node):
    def __init__(self):
        super().__init__('mjpeg_bridge')
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.RELIABLE,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1
        )
        self.pub = self.create_publisher(Image, OUT_TOPIC, qos_profile)
        self.bridge = CvBridge()
        self.cap = cv2.VideoCapture(URL)
        if not self.cap.isOpened():
            self.get_logger().error(f'Cannot open MJPEG URL: {URL}')
            raise RuntimeError(f'Cannot open MJPEG URL: {URL}')
        self.timer = self.create_timer(0.0, self.tick)  # spin as fast as frames arrive
        self.get_logger().info('MJPEG bridge started')

    def tick(self):
        ok, frame = self.cap.read()  # OpenCV already decoded JPEG → BGR
        if not ok:
            self.get_logger().warn('No frame received from MJPEG stream')
            return
        # Convert OpenCV BGR frame to ROS Image message
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_link'
        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = MjpegBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
