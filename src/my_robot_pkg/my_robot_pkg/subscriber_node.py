import rclpy
from rclpy.node import Node
from my_robot_msgs.msg import SensorData

class SensorSubscriber(Node):
    def __init__(self):
        super().__init__('sensor_subscriber')
        self.subscription = self.create_subscription(
            SensorData,
            'sensor_data',
            self.listener_callback,
            10)
        self.get_logger().info('Sensor Subscriber Node Started')

    def listener_callback(self, msg):
        self.get_logger().info(
            f'Received → ID: {msg.sensor_id} | Reading: {msg.reading:.2f} | Status: {msg.status}'
        )

def main(args=None):
    rclpy.init(args=args)
    node = SensorSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
