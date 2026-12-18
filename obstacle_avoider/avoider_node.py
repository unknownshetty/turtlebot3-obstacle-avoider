import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TwistStamped


class ObstacleAvoider(Node):
    def __init__(self):
        super().__init__('obstacle_avoider')

        # Settings you can change without editing code
        self.declare_parameter('safe_distance', 0.5)    # start turning below this
        self.declare_parameter('clear_distance', 0.8)   # stop turning above this
        self.declare_parameter('linear_speed', 0.15)
        self.declare_parameter('angular_speed', 0.8)

        # State: are we in the middle of a turn, and which way?
        self.turning = False
        self.turn_dir = 1.0

        # Listen to the LiDAR, talk to the wheels
        self.create_subscription(
            LaserScan, 'scan', self.scan_callback, qos_profile_sensor_data)
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)

        self.get_logger().info('Obstacle avoider started')

    @staticmethod
    def min_range(values):
        # Ignore invalid readings (inf, nan, 0)
        valid = [r for r in values if math.isfinite(r) and r > 0.0]
        return min(valid) if valid else float('inf')

    def scan_callback(self, msg):
        ranges = list(msg.ranges)
        n = len(ranges)
        k = max(1, n // 18)  # about 20 degrees each side of front

        # Index 0 is straight ahead, positive angles are to the left
        front = self.min_range(ranges[:k] + ranges[-k:])
        left = self.min_range(ranges[n // 12: n // 4])
        right = self.min_range(ranges[-(n // 4): -(n // 12)])

        safe = self.get_parameter('safe_distance').value
        clear = self.get_parameter('clear_distance').value
        lin = self.get_parameter('linear_speed').value
        ang = self.get_parameter('angular_speed').value

        # Decide: keep turning until well clear, pick direction only once
        if self.turning:
            if front > clear:
                self.turning = False
        elif front < safe:
            self.turning = True
            self.turn_dir = 1.0 if left > right else -1.0

        cmd = TwistStamped()
        cmd.header.stamp = self.get_clock().now().to_msg()

        if self.turning:
            cmd.twist.angular.z = ang * self.turn_dir
            self.get_logger().info(
                f'Obstacle at {front:.2f} m, turning', throttle_duration_sec=1.0)
        else:
            cmd.twist.linear.x = lin

        self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
