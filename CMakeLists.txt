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
  # Filament (Apache 2.0): fertiges Paket, liegt schon unter build/extern oder wird geladen
  set(FILAMENT ${CMAKE_SOURCE_DIR}/build/extern/filament/filament)
  if(NOT EXISTS ${FILAMENT}/bin/matc)
    FetchContent_Declare(filament URL https://github.com/google/filament/releases/download/v1.82.0/filament-v1.82.0-mac.tgz URL_HASH SHA256=7e2b8e2994321b5d3b0bccdda72aec64851de95566cdb64409fc6288d79eaf61)
    FetchContent_MakeAvailable(filament)
    set(FILAMENT ${filament_SOURCE_DIR})
  endif()
  set(MATS)
  foreach(M welt geist laub gras wasser umriss wirkung)
    set(SRC ${CMAKE_SOURCE_DIR}/src/materialien/${M}.mat)
    set(ART)
    if(M STREQUAL "geist")
      set(SRC ${CMAKE_SOURCE_DIR}/src/materialien/welt.mat)
      set(ART -TBLENDING=masked)
    elseif(M STREQUAL "welt")
      set(ART -TBLENDING=opaque)
    endif()
    add_custom_command(OUTPUT ${CMAKE_BINARY_DIR}/materialien/${M}.filamat COMMAND ${CMAKE_COMMAND} -E make_directory ${CMAKE_BINARY_DIR}/materialien COMMAND ${FILAMENT}/bin/matc -p desktop -a metal ${ART} -o ${CMAKE_BINARY_DIR}/materialien/${M}.filamat ${SRC} DEPENDS ${SRC} ${CMAKE_SOURCE_DIR}/src/materialien/instanz.glsl ${CMAKE_SOURCE_DIR}/src/materialien/licht.glsl VERBATIM)
    list(APPEND MATS ${CMAKE_BINARY_DIR}/materialien/${M}.filamat)
  endforeach()
  target_include_directories(Imperia SYSTEM PRIVATE ${FILAMENT}/include)
  target_link_directories(Imperia PRIVATE ${FILAMENT}/lib/arm64)
  set_source_files_properties(src/game/fila.mm PROPERTIES COMPILE_OPTIONS "-fobjc-arc")
  target_link_libraries(Imperia imperia_core raylib filament-iblprefilter filament backend bluegl bluevk filabridge filaflat utils geometry smol-v ibl abseil perfetto zstd "-framework Cocoa" "-framework Metal" "-framework QuartzCore" "-framework CoreVideo" "-framework IOSurface" "-framework IOKit")
  target_compile_options(Imperia PRIVATE -Wall -Wextra -Wno-missing-field-initializers)
  set_target_properties(Imperia PROPERTIES MACOSX_BUNDLE_INFO_PLIST ${CMAKE_SOURCE_DIR}/src/game/Info.plist.in)
  add_custom_target(imperia_assets ALL DEPENDS ${MATS}
    COMMAND ${CMAKE_COMMAND} -E rm -rf $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/data $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/assets
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_SOURCE_DIR}/data $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/data
    COMMAND ${CMAKE_COMMAND} -E rm -rf $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/mods
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_SOURCE_DIR}/mods $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/mods
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_SOURCE_DIR}/assets $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/assets
    COMMAND ${CMAKE_COMMAND} -E copy_directory ${CMAKE_BINARY_DIR}/materialien $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/assets/materialien
    COMMAND ${CMAKE_COMMAND} -E copy ${FILAMENT}/LICENSE $<TARGET_BUNDLE_CONTENT_DIR:Imperia>/Resources/LIZENZ-Filament.txt)
  add_dependencies(imperia_assets Imperia)
endif()
