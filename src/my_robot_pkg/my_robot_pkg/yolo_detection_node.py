import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import json

# YOLOv8 import with graceful fallback
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

class YoloDetectionNode(Node):
    def __init__(self):
        super().__init__('yolo_detection_node')

        # Parameters
        self.declare_parameter('model', 'yolov8n.pt')
        self.declare_parameter('confidence', 0.5)
        self.declare_parameter('image_topic', '/camera_sensor/image_raw')

        model_name = self.get_parameter('model').value
        self.confidence = self.get_parameter('confidence').value
        image_topic = self.get_parameter('image_topic').value

        # CV Bridge — converts ROS images to OpenCV
        self.bridge = CvBridge()

        # Load YOLOv8 model
        if YOLO_AVAILABLE:
            self.get_logger().info(f'Loading YOLOv8 model: {model_name}')
            self.model = YOLO(model_name)
            self.get_logger().info('YOLOv8 model loaded successfully')
        else:
            self.get_logger().error('Ultralytics not found. Install with: pip install ultralytics')
            return

        # Subscriber — raw camera feed
        self.image_sub = self.create_subscription(
            Image,
            image_topic,
            self.image_callback,
            10)

        # Publishers
        self.annotated_pub = self.create_publisher(
            Image, '/yolo/annotated_image', 10)

        self.detections_pub = self.create_publisher(
            Detection2DArray, '/yolo/detections', 10)

        self.detection_summary_pub = self.create_publisher(
            String, '/yolo/detection_summary', 10)

        self.frame_count = 0
        self.get_logger().info(
            f'YOLOv8 Detection Node ready\n'
            f'  Subscribed to: {image_topic}\n'
            f'  Confidence threshold: {self.confidence}\n'
            f'  Publishing annotated feed to: /yolo/annotated_image\n'
            f'  Publishing detections to: /yolo/detections'
        )

    def image_callback(self, msg):
        self.frame_count += 1

        # Convert ROS Image message to OpenCV BGR image
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'CV Bridge error: {e}')
            return

        # Run YOLOv8 inference
        results = self.model(cv_image, conf=self.confidence, verbose=False)

        # Build Detection2DArray message
        detection_array = Detection2DArray()
        detection_array.header = msg.header

        detected_objects = []

        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get detection info
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    class_name = self.model.names[cls_id]
                    x1, y1, x2, y2 = box.xyxy[0].tolist()

                    detected_objects.append({
                        'class': class_name,
                        'confidence': round(conf, 3),
                        'bbox': [round(x1), round(y1), round(x2), round(y2)]
                    })

                    # Build Detection2D message
                    det = Detection2D()
                    hypothesis = ObjectHypothesisWithPose()
                    hypothesis.hypothesis.class_id = class_name
                    hypothesis.hypothesis.score = conf
                    det.results.append(hypothesis)

                    # Bounding box centre and size
                    det.bbox.center.position.x = float((x1 + x2) / 2)
                    det.bbox.center.position.y = float((y1 + y2) / 2)
                    det.bbox.size_x = float(x2 - x1)
                    det.bbox.size_y = float(y2 - y1)

                    detection_array.detections.append(det)

        # Publish detections
        self.detections_pub.publish(detection_array)

        # Publish detection summary as string
        summary_msg = String()
        summary_msg.data = json.dumps({
            'frame': self.frame_count,
            'detections': len(detected_objects),
            'objects': detected_objects
        })
        self.detection_summary_pub.publish(summary_msg)

        # Get annotated frame from YOLOv8
        annotated_frame = results[0].plot()

        # Add frame counter overlay
        cv2.putText(annotated_frame,
                    f'Frame: {self.frame_count} | Detections: {len(detected_objects)}',
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Publish annotated image back to ROS 2
        try:
            annotated_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            annotated_msg.header = msg.header
            self.annotated_pub.publish(annotated_msg)
        except Exception as e:
            self.get_logger().error(f'Annotated publish error: {e}')

        # Log every 30 frames
        if self.frame_count % 30 == 0:
            self.get_logger().info(
                f'Frame {self.frame_count} | '
                f'Detected {len(detected_objects)} objects: '
                f'{[o["class"] for o in detected_objects]}'
            )

def main(args=None):
    rclpy.init(args=args)
    node = YoloDetectionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
