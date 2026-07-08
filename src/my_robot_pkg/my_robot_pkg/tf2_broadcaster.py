import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
import math

class RobotTFBroadcaster(Node):
    def __init__(self):
        super().__init__('robot_tf_broadcaster')
        self.broadcaster = TransformBroadcaster(self)
        self.timer = self.create_timer(0.1, self.broadcast_transforms)
        self.angle = 0.0
        self.get_logger().info('TF2 Broadcaster started')

    def broadcast_transforms(self):
        current_time = self.get_clock().now().to_msg()

        # Base link → Camera frame
        camera_tf = TransformStamped()
        camera_tf.header.stamp = current_time
        camera_tf.header.frame_id = 'base_link'
        camera_tf.child_frame_id = 'camera_frame'
        camera_tf.transform.translation.x = 0.2
        camera_tf.transform.translation.y = 0.0
        camera_tf.transform.translation.z = 0.15
        camera_tf.transform.rotation.x = 0.0
        camera_tf.transform.rotation.y = 0.0
        camera_tf.transform.rotation.z = 0.0
        camera_tf.transform.rotation.w = 1.0

        # Base link → Inspection sensor frame (moves to simulate robot motion)
        sensor_tf = TransformStamped()
        sensor_tf.header.stamp = current_time
        sensor_tf.header.frame_id = 'base_link'
        sensor_tf.child_frame_id = 'sensor_frame'
        sensor_tf.transform.translation.x = math.cos(self.angle) * 0.3
        sensor_tf.transform.translation.y = math.sin(self.angle) * 0.3
        sensor_tf.transform.translation.z = 0.05
        sensor_tf.transform.rotation.x = 0.0
        sensor_tf.transform.rotation.y = 0.0
        sensor_tf.transform.rotation.z = math.sin(self.angle / 2)
        sensor_tf.transform.rotation.w = math.cos(self.angle / 2)

        self.broadcaster.sendTransform(camera_tf)
        self.broadcaster.sendTransform(sensor_tf)

        self.angle += 0.05
        if self.angle > 2 * math.pi:
            self.angle = 0.0

def main(args=None):
    rclpy.init(args=args)
    node = RobotTFBroadcaster()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
