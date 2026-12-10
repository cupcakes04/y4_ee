cmake_minimum_required(VERSION 3.8)
project(fyp_bringup)

find_package(ament_cmake REQUIRED)

# No code to compile. Data folders -> share/fyp_bringup/; the scripts also as `ros2 run`.
install(DIRECTORY launch scripts config DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/make_world.py scripts/goal_check.py DESTINATION lib/${PROJECT_NAME})

ament_package()
