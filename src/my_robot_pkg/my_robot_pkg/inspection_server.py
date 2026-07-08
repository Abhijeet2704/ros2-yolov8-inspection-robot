import rclpy
from rclpy.node import Node
from my_robot_msgs.srv import InspectionCommand
import random

class InspectionServer(Node):
    def __init__(self):
        super().__init__('inspection_server')
        self.srv = self.create_service(
            InspectionCommand,
            'run_inspection',
            self.handle_inspection)
        self.get_logger().info('Inspection Server ready and waiting...')

    def handle_inspection(self, request, response):
        self.get_logger().info(
            f'Received command: {request.command} for Pipeline ID: {request.pipeline_id}')

        if request.command == 'START':
            anomalies = random.randint(0, 5)
            response.success = True
            response.anomalies_detected = anomalies
            if anomalies == 0:
                response.message = f'Pipeline {request.pipeline_id}: No anomalies found. All clear.'
            else:
                response.message = f'Pipeline {request.pipeline_id}: WARNING — {anomalies} anomalies detected!'
        elif request.command == 'STOP':
            response.success = True
            response.anomalies_detected = 0
            response.message = f'Pipeline {request.pipeline_id}: Inspection stopped safely.'
        else:
            response.success = False
            response.anomalies_detected = 0
            response.message = f'Unknown command: {request.command}'

        self.get_logger().info(f'Responding: {response.message}')
        return response

def main(args=None):
    rclpy.init(args=args)
    node = InspectionServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
