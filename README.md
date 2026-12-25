# turtlebot3_speed_zones

Speed restricted zones for TurtleBot3 using the Nav2 SpeedFilter costmap filter.

## Approach
A speed mask (PGM + YAML) is served by `filter_mask_server` on `/filter_mask`.
`costmap_filter_info_server` describes it on `/costmap_filter_info`.
The `SpeedFilter` plugin in both costmaps publishes `/speed_limit`, which the
controller server applies.

## Zones (map frame, metres)
- Light slowdown: x -1.8..-0.6, y -0.8..0.4 -> 60 % of max speed
- Very slow: x 0.6..1.6, y -1.6..-0.6 -> 30 % of max speed

## Build
    cd ~/recruitment_ws
    colcon build --symlink-install --packages-select turtlebot3_speed_zones
    source install/setup.bash

## Run
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
    # in a second terminal
    export TURTLEBOT3_MODEL=burger
    ros2 launch turtlebot3_speed_zones speed_zones.launch.py

Set the 2D Pose Estimate in RViz, then send a Nav2 Goal across a zone.
Watch `/speed_limit` and `/cmd_vel`.

## Regenerate the mask
    python3 tools/generate_speed_mask.py --map-yaml ../turtlebot3_navigation2/map/map.yaml
