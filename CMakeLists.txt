cmake_minimum_required(VERSION 3.0.2)
project(multi_uav_control)

## ================= 编译 C++11 =================
add_compile_options(-std=c++11)

## ================= 查找依赖 =================
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  geometry_msgs
  sensor_msgs
  nav_msgs
)

## ================= Catkin 包设置 =================
catkin_package(
  CATKIN_DEPENDS roscpp rospy std_msgs geometry_msgs sensor_msgs nav_msgs
)

## ================= include 目录 =================
include_directories(
  include
  ${catkin_INCLUDE_DIRS}
  src
)

## ================= serial 库 =================
find_package(serial REQUIRED)   # 确保你系统已安装 serial 包
include_directories(${serial_INCLUDE_DIRS})

## ================= 可执行文件 =================
add_executable(fcu_bridge_001 src/fcu_bridge_001.cpp src/fcu_bridge.h)
add_executable(fcu_bridge_002 src/fcu_bridge_002.cpp src/fcu_bridge.h)
add_executable(fcu_bridge_003 src/fcu_bridge_003.cpp src/fcu_bridge.h)
add_executable(fcu_bridge_004 src/fcu_bridge_004.cpp src/fcu_bridge.h)
add_executable(fcu_command src/fcu_command.cpp)

## ================= 链接库 =================
target_link_libraries(fcu_bridge_001 ${catkin_LIBRARIES} ${serial_LIBRARIES})
target_link_libraries(fcu_bridge_002 ${catkin_LIBRARIES} ${serial_LIBRARIES})
target_link_libraries(fcu_bridge_003 ${catkin_LIBRARIES} ${serial_LIBRARIES})
target_link_libraries(fcu_bridge_004 ${catkin_LIBRARIES} ${serial_LIBRARIES})
target_link_libraries(fcu_command ${catkin_LIBRARIES})
