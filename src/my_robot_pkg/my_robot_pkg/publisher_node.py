import rclpy
from rclpy.node import Node
from my_robot_msgs.msg import SensorData

class SensorPublisher(Node):
    def __init__(self):
        super().__init__('sensor_publisher')
        self.publisher_ = self.create_publisher(SensorData, 'sensor_data', 10)
        self.timer = self.create_timer(1.0, self.publish_data)
        self.count = 0
        self.get_logger().info('Sensor Publisher Node Started')

    def publish_data(self):
        msg = SensorData()
        msg.reading = float(self.count * 1.5)
        msg.status = 'OK' if self.count % 5 != 0 else 'CALIBRATING'
        msg.sensor_id = 1
        msg.timestamp = self.get_clock().now().to_msg()
        self.publisher_.publish(msg)
        self.get_logger().info(
            f'Publishing → ID: {msg.sensor_id} | Reading: {msg.reading:.2f} | Status: {msg.status}'
        )
        self.count += 1

def main(args=None):
    rclpy.init(args=args)
    node = SensorPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
