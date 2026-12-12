cmake_minimum_required(VERSION 3.8)
project(fyp_dynamic_critic)

if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(nav2_mppi_controller REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp REQUIRED)

# The critic is built into a shared library (.so) that controller_server opens at run time.
add_library(${PROJECT_NAME} SHARED src/dynamic_obstacle_critic.cpp)
target_include_directories(${PROJECT_NAME} PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
target_compile_features(${PROJECT_NAME} PUBLIC cxx_std_17)
ament_target_dependencies(${PROJECT_NAME} nav2_mppi_controller pluginlib rclcpp)

# Registry entry: "nav2_mppi_controller's loader, read critics.xml from this package"
# (writes share/ament_index/resource_index/nav2_mppi_controller__pluginlib__plugin/fyp_dynamic_critic).
pluginlib_export_plugin_description_file(nav2_mppi_controller critics.xml)

install(TARGETS ${PROJECT_NAME}
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)
install(DIRECTORY include/ DESTINATION include)

ament_export_include_directories(include)
ament_export_libraries(${PROJECT_NAME})
ament_export_dependencies(nav2_mppi_controller pluginlib rclcpp)
ament_package()
