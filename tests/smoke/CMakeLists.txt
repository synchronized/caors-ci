# SPDX-License-Identifier: MIT
# Copyright (c) 2026 CAORS contributors

cmake_minimum_required(VERSION 3.23)
project(toolchain_smoke LANGUAGES CXX)
if(NOT CMAKE_CXX_COMPILER_ID STREQUAL EXPECTED_ID)
  message(FATAL_ERROR "编译器不匹配 ${CMAKE_CXX_COMPILER_ID}")
endif()
add_executable(smoke main.cpp)
target_compile_features(smoke PRIVATE cxx_std_20)
enable_testing()
add_test(NAME smoke COMMAND smoke)
