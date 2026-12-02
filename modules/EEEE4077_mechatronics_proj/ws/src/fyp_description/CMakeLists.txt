cmake_minimum_required(VERSION 3.8)
project(fyp_description)

find_package(ament_cmake REQUIRED)

# No code to compile: just install the data folders into share/fyp_description/
install(
  DIRECTORY urdf launch config worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
