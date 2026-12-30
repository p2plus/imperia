cmake_minimum_required(VERSION 3.24)
set(CMAKE_OSX_DEPLOYMENT_TARGET "13.0" CACHE STRING "")
project(Imperia VERSION 1.0.0 LANGUAGES C CXX OBJC OBJCXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "" FORCE)
endif()

include(FetchContent)
set(BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
FetchContent_Declare(raylib GIT_REPOSITORY https://github.com/raysan5/raylib.git GIT_TAG 5.5 GIT_SHALLOW TRUE)
FetchContent_Declare(quickjs GIT_REPOSITORY https://github.com/quickjs-ng/quickjs.git GIT_TAG v0.10.1 GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(raylib quickjs)

# Simulation und Skripte: ohne raylib, ohne Uhr. -ffp-contract=off hält Fließkomma reproduzierbar.
add_library(imperia_core STATIC src/sim/defs.cpp src/sim/mapgen.cpp src/sim/path.cpp src/sim/world.cpp src/script/script.cpp)
target_include_directories(imperia_core PUBLIC src)
target_link_libraries(imperia_core PUBLIC qjs)
target_compile_options(imperia_core PRIVATE -Wall -Wextra -ffp-contract=off)

add_executable(imperia_headless src/tools/headless.cpp)
target_link_libraries(imperia_headless imperia_core)
target_compile_definitions(imperia_headless PRIVATE IMPERIA_DATA="${CMAKE_SOURCE_DIR}/data")

add_executable(imperia_tests tests/tests.cpp)
target_link_libraries(imperia_tests imperia_core)
target_compile_definitions(imperia_tests PRIVATE IMPERIA_DATA="${CMAKE_SOURCE_DIR}/data" IMPERIA_MODS="${CMAKE_SOURCE_DIR}/mods")
enable_testing()
add_test(NAME imperia COMMAND imperia_tests)

if(EXISTS ${CMAKE_SOURCE_DIR}/src/game/main.cpp)
  file(GLOB GAME_SRC CONFIGURE_DEPENDS src/game/*.cpp src/game/*.mm)
  set(ICNS ${CMAKE_SOURCE_DIR}/assets/Imperia.icns)
  set_source_files_properties(${ICNS} PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
  add_executable(Imperia MACOSX_BUNDLE ${GAME_SRC} ${ICNS})
  target_link_libraries(Imperia imperia_core raylib "-framework Cocoa")
  target_compile_options(Imperia PRIVATE -Wall -Wextra -Wno-missing-field-initializers)
  set_target_properties(Imperia PROPERTIES MACOSX_BUNDLE_INFO_PLIST ${CMAKE_SOURCE_DIR}/src/game/Info.plist.in)
  add_custom_target(imperia_assets ALL
    COMMAND ${CMAKE_COMMAND} -E rm -rf $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/data $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/assets
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_SOURCE_DIR}/data $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/data
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_SOURCE_DIR}/assets $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/assets
    DEPENDS Imperia)
endif()
