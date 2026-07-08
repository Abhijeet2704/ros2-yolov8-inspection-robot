import rclpy
from rclpy.node import Node
from my_robot_msgs.srv import InspectionCommand

class InspectionClient(Node):
    def __init__(self):
        super().__init__('inspection_client')
        self.client = self.create_client(InspectionCommand, 'run_inspection')

        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for inspection server...')

        self.get_logger().info('Server found. Sending inspection request...')
        self.send_request('START', 42)

    def send_request(self, command, pipeline_id):
        request = InspectionCommand.Request()
        request.command = command
        request.pipeline_id = pipeline_id

        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        response = future.result()
        self.get_logger().info(f'Result → Success: {response.success}')
        self.get_logger().info(f'Message: {response.message}')
        self.get_logger().info(f'Anomalies detected: {response.anomalies_detected}')

def main(args=None):
    rclpy.init(args=args)
    node = InspectionClient()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
