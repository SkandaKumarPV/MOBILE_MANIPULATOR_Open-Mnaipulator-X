# Autonomous Mobile Manipulator — Pick & Place

![Pick and Place demo](image.png)

🔹 Autonomous Mobile Manipulator – Pick and Place (ROS 2 + MoveIt2 + Nav2)

Tech Stack: ROS 2 (Humble), Gazebo, Nav2, MoveIt2, xArm, Python, Linux

## Project Summary

This repository integrates a TurtleBot3 mobile base with an xArm manipulator to perform fully autonomous pick-and-place tasks in simulation (Gazebo) and on hardware. The system uses Nav2 for navigation and AMCL localization, and MoveIt2 for arm motion planning and manipulation. A coordinator node orchestrates the full task pipeline: navigate to object → plan & execute grasp → navigate to goal → place object.

## Key Features

- Nav2-based autonomous navigation using a pre-built map and AMCL localization.
- MoveIt2 motion planning for xArm with collision-aware trajectories.
- Simulated grasping via MoveIt2 attach/detach collision objects.
- End-to-end orchestration: navigation + manipulation pipeline.
- TF, URDF, and planning-scene validation and debugging utilities included.

## Architecture & Workflow

The high-level workflow is shown below (Mermaid). The coordinator node sequences Nav2 and MoveIt2 actions and handles attach/detach for simulated grasping.

```mermaid
flowchart TD
  A[Start] --> B[Load Map & TF]
  B --> C[AMCL Localization]
  C --> D[Plan Nav2 Path to Pickup]
  D --> E[Move Base to Pickup]
  E --> F[Perceive & Localize Object]
  F --> G[MoveIt2: Plan Grasp]
  G --> H[Execute Arm Grasp]
  H --> I[Attach Object (Planning Scene)]
  I --> J[Plan Nav2 Path to Drop-off]
  J --> K[Move Base to Drop-off]
  K --> L[MoveIt2: Plan Place]
  L --> M[Execute Place & Detach]
  M --> N[Task Complete]
```

## Components

- Navigation: Nav2 stack with localization (AMCL) and path planning.
- Manipulation: MoveIt2 configuration and planners for the xArm.
- Simulation: Gazebo worlds and URDF for TurtleBot3 + xArm.
- Orchestrator: Python node that sequences navigation and manipulation (see [nav2_move.py](nav2_move.py#L1) and [pick_place_nav.py](pick_place_nav.py#L1)).

## Prerequisites

- Ubuntu 22.04 (recommended) or compatible Linux distribution.
- ROS 2 Humble installed and sourced.
- Gazebo (compatible with Humble), MoveIt2 and Nav2 stacks installed.
- Colcon build tools and Python 3.10+.

## Build & Install (quick)

1. Source ROS 2 Humble:

```bash
source /opt/ros/humble/setup.bash
```

2. From the workspace root:

```bash
colcon build --symlink-install
source install/setup.bash
```

3. If you use overlays (recommended), source your workspace's `local_setup.bash` after each build.

## Launching the System (simulation)

1. Start Gazebo world containing the mobile manipulator.

```bash
ros2 launch <your_world_package> gazebo_launch.launch.py
```

2. Start Nav2 with your map and parameters:

```bash
ros2 launch nav2_bringup bringup_launch.py map:=<path/to/map.yaml> params_file:=<nav2_params.yaml>
```

3. Start MoveIt2 for the xArm (your MoveIt2 launch):

```bash
ros2 launch xarm_moveit_config moveit_planning_execution.launch.py
```

4. Run the coordinator/orchestrator node (examples):

```bash
python3 nav2_move.py    # simple nav + manipulation demo
python3 pick_place_nav.py  # full pick-and-place pipeline
```

Adjust Python paths and execution permissions as needed.

## How the Pipeline Works (detailed)

1. Map & Localization

- The map is loaded at Nav2 startup; AMCL provides pose estimates for the mobile base.

2. Navigation to Pickup

- The orchestrator requests a Nav2 goal to move the base to a predefined pickup pose.

3. Perception & Grasp Pose

- Once the base is near the object, a perception component (camera/TF pipeline) estimates the object pose relative to the robot.
- The grasp pose is computed and sent to MoveIt2 for planning.

4. MoveIt2 Grasp Planning & Execution

- MoveIt2 plans a collision-free trajectory considering the combined robot (base + arm) by using correct TF and planning scene information.
- On success the arm executes the trajectory and then the orchestrator calls the planning-scene attach service so the object moves with the end-effector.

5. Transport & Place

- With the object attached, the orchestrator sends a Nav2 goal to the drop-off location.
- At the drop-off, MoveIt2 plans a place trajectory and the orchestrator detaches the object on completion.

6. Validation & Safety

- The system validates TF frames, URDF joint limits, and planning scene collisions before motions.
- Timeouts and recovery behaviors in Nav2 help handle failed path executions.

## Tuning Tips

- Verify TF: ensure `tf_static` and joint_state publishers are correct and frames are consistent.
- URDF: check collision geometry and joint origins for the xArm and base.
- MoveIt2: tune planners (OMPL/RRTConnect/CHOMP) and increase planning time when necessary.
- Nav2: tune costmap inflation/radii and recovery behaviors for safe navigation with the arm mounted.

## Testing & Validation

- Run integrated simulation first (Gazebo + Nav2 + MoveIt2) before hardware testing.
- Use RViz2 to visualize planning scenes, TF, and Nav2 paths.

## Adding Images

You can add images (screenshots or GIFs) to illustrate the system in action. Place them in an `assets/` directory and reference them in this README using standard Markdown image links.

Example:

```markdown
![Pick and Place demo](assets/pick_place_demo.png)
```

## Where to Look

- Orchestrator nodes: [nav2_move.py](nav2_move.py#L1) and [pick_place_nav.py](pick_place_nav.py#L1).
- MoveIt2 configs: see `pymoveit2/` and related packages in `src/` for MoveIt2 setup and planners.

## Next Steps

- Add example images to `assets/` and they will display inline above.
- If you want, I can also export the Mermaid diagram as an image and add it to the repo.

---

If you'd like tweaks (more platform-specific install steps, CI for simulation testing, or an exported diagram image), tell me which and I'll add them.
