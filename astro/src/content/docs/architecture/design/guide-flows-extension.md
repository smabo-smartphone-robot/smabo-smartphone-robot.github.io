---
title: "Guide flows: Extensions"
description: "Sequence diagrams for the guides that add smabo-ros."
---

## smabo-ros

Guide: [smabo-ros](/guides/smabo-ros/). "smabo-ros" in the diagrams means the nodes other than `server_bridge`, such as Nav2, MoveIt 2 and your own nodes.

### Starting and converting data

For connecting, see [the startup procedure](/architecture/design/guide-flows-basic/#startup-procedure). Once connected, `server_bridge` converts in both directions (@fig-g51).

<pre class="mermaid">
sequenceDiagram
    participant esp as smabo-mcu
    participant app as smabo-app (face, sensors)
    participant srv as Server (in smabo-app)
    participant hb as server_bridge
    participant ros as smabo-ros

    par Sensor values
        esp-&gt;&gt;srv: /odom, /scan, /joint_states
        app-&gt;&gt;srv: /imu/data, /gps/fix and others
        srv-&gt;&gt;hb: Deliver
        Note over hb: Convert the time to ROS time
        hb-&gt;&gt;ros: Publish on the ROS 2 topic of the same name
    and Commands
        ros-&gt;&gt;hb: /cmd_vel, /joint_trajectory, /robot_face/look_at and others
        hb-&gt;&gt;srv: Send on the topic of the same name
        srv-&gt;&gt;esp: /cmd_vel, /joint_trajectory
        srv-&gt;&gt;app: /robot_face/look_at and others
    end
</pre>

: Starting and converting data {#fig-g51}

## Navigation

Guide: [Navigation](/guides/nav/)

@fig-robot-nav is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![The finished navigation robot. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/nav.png)

: The finished navigation robot: the encoder mobile robot with a LiDAR {#fig-robot-nav}

### Enabling encoder driving and the LiDAR

@fig-h88 shows enabling encoder driving and the LiDAR.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "dc_drive", "encoder" and "lidar"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/mode {"encoder_drive": true, "lidar": true, …}
    srv-&gt;&gt;esp: POST /mode (relayed)
    Note over esp: Save, and start reading the encoders and LiDAR
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /mobile_robot_info
    loop While running
        esp-&gt;&gt;srv: /scan, /odom
    end
</pre>

: Enabling encoder driving and the LiDAR {#fig-h88}

### Starting Nav2

@fig-c19 shows starting Nav2.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant rm as robot_manager
    participant sr as stack_runner
    participant nav as Nav2

    user-&gt;&gt;ui: Click "Start Nav2"
    ui-&gt;&gt;rm: Service /robot/start_stack (stack: nav)
    rm-&gt;&gt;sr: /robot/state (start nav, the robot's speed and size limits)
    sr-&gt;&gt;nav: Start (child process)
    rm-&gt;&gt;ui: /robot/state (nav.running: true)
    Note over ui: Shows "Nav2 running, no map"
</pre>

: Starting Nav2 {#fig-c19}

### Making a map (SLAM)

For the flow when saving fails, see the diagram in [Starting Navigation, and switching between SLAM and map navigation](/architecture/design/smabo-ros/#starting-navigation-and-switching-between-slam-and-map-navigation) (@fig-k90).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant nm as nav_manager
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;ui: Click "Start SLAM"
    ui-&gt;&gt;nm: Service /nav/start_mapping
    Note over nm: Start Cartographer
    loop Until the map is done
        user-&gt;&gt;web: Drive with the controller
        web-&gt;&gt;srv: /cmd_vel
        srv-&gt;&gt;esp: /cmd_vel
        esp-&gt;&gt;srv: /scan, /odom
        srv-&gt;&gt;nm: /scan, /odom (to Cartographer via server_bridge)
        nm-&gt;&gt;ui: /map (the map Cartographer makes)
    end
    user-&gt;&gt;ui: Enter a map name and "Save"
    ui-&gt;&gt;nm: Service /nav/save_map (name)
    Note over nm: Save the map to a file
    nm--&gt;&gt;ui: success: true
    ui-&gt;&gt;nm: Service /nav/stop
</pre>

: Making a map (SLAM) {#fig-k90}

### Navigation

@fig-h45 shows navigation.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant nm as nav_manager
    participant nav as Nav2
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;ui: Pick a map and "Start navigation"
    ui-&gt;&gt;nm: Service /nav/start_navigation (name)
    Note over nm: Start map_server and AMCL
    alt Switched straight from SLAM on the same map
        nm-&gt;&gt;nm: Pass the position from SLAM to AMCL (/initialpose)
    else Otherwise, or the position is off
        user-&gt;&gt;ui: Give the current position with "Pose estimate"
        ui-&gt;&gt;nm: /initialpose (to AMCL)
    end
    user-&gt;&gt;ui: Give the position and heading with "Nav2 goal"
    ui-&gt;&gt;nav: Action /navigate_to_pose
    loop Until it arrives
        esp-&gt;&gt;srv: /scan, /odom
        srv-&gt;&gt;nav: /scan, /odom (via server_bridge)
        Note over nav: Plan the route from its position and avoid obstacles
        nav-&gt;&gt;srv: /cmd_vel (via server_bridge)
        srv-&gt;&gt;esp: /cmd_vel
    end
    nav--&gt;&gt;ui: Action result
</pre>

: Navigation {#fig-h45}

Nav2 and manual operation have no priority over each other, and if both send at once, both arrive. Do not move it by hand during navigation ([Control](/architecture/design/routing/#control-only-one-browser-can-drive-at-a-time)).

## Motion planning

Guide: [Motion Planning](/guides/plan/)

@fig-robot-plan is smabo after finishing this guide. The wiring and the servos and battery box hidden inside are not drawn.

![smabo used for motion planning. A phone showing blue eyes is attached to the front of the white body](/images/design/robots/arm.png)

: smabo used for motion planning: the same shape as the robot arm {#fig-robot-plan}

### Servo setup

@fig-c10 shows servo setup.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant web as smabo-web
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;web: Enable "arm_joint_1" to "arm_joint_4" and "Save" with "manual"
    web-&gt;&gt;srv: POST /devices/smabo-mcu/config {"servos": {"joints": …}}
    srv-&gt;&gt;esp: POST /config (relayed)
    Note over esp: Save, and rebuild the servos with the new settings
    esp--&gt;&gt;web: {"ok": true} (via the server)
    esp-&gt;&gt;srv: /config (notice of the change)
    srv-&gt;&gt;web: /config, /joint_info
    web-&gt;&gt;srv: Read again with GET /devices/smabo-mcu/config
</pre>

: Servo setup {#fig-c10}

### Starting MoveIt

@fig-d51 shows starting MoveIt.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant rm as robot_manager
    participant sr as stack_runner
    participant mg as MoveIt 2 (move_group)

    user-&gt;&gt;ui: Click "Start MoveIt"
    ui-&gt;&gt;rm: Service /robot/start_stack (stack: plan)
    rm-&gt;&gt;sr: /robot/state (start plan, joint ranges and speeds)
    sr-&gt;&gt;mg: Start (child process)
    rm-&gt;&gt;ui: /robot/state (plan.running: true)
    Note over ui: Shows "Motion planning: running"
</pre>

: Starting MoveIt {#fig-d51}

### Setting the goal pose and planning

@fig-k14 shows setting the goal pose and planning.

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant mg as MoveIt 2 (move_group)

    user-&gt;&gt;ui: Give the planning group "arm" and each joint's goal angle
    user-&gt;&gt;ui: Click "Plan"
    ui-&gt;&gt;mg: Service /plan_kinematic_path (goal angles)
    Note over mg: Calculate a collision-free trajectory from the current pose to the goal
    mg--&gt;&gt;ui: Trajectory (or the reason it failed)
    Note over ui: Show the trajectory in 3D
</pre>

: Setting the goal pose and planning {#fig-k14}

### Running

"Plan and execute" continues into this flow when planning succeeds (@fig-k2).

<pre class="mermaid">
sequenceDiagram
    actor user as Person
    participant ui as smabo-ros's control screen
    participant mg as MoveIt 2 (move_group)
    participant tb as servo_trajectory_bridge
    participant srv as Server (in smabo-app)
    participant esp as smabo-mcu

    user-&gt;&gt;ui: Click "Execute"
    ui-&gt;&gt;mg: Action /execute_trajectory (trajectory)
    mg-&gt;&gt;tb: Action FollowJointTrajectory
    tb-&gt;&gt;srv: /joint_trajectory (every point of the trajectory, via server_bridge)
    srv-&gt;&gt;esp: /joint_trajectory
    Note over esp: Move the arm on the time of each point
    esp-&gt;&gt;srv: /joint_states (the joints' current angles)
    srv-&gt;&gt;tb: /joint_states (via server_bridge)
    alt Every joint reached its goal within 2 s of the trajectory's end
        tb--&gt;&gt;mg: Success
    else It did not
        tb--&gt;&gt;mg: Failure (GOAL_TOLERANCE_VIOLATED and the joints that were off)
    end
    mg--&gt;&gt;ui: Result
</pre>

: Running {#fig-k2}

Servos such as the SG90 do not report their real angle, and the microcontroller's `/joint_states` is the angle it is giving the servos. So success means "the microcontroller moved it to the goal angles"; it cannot tell whether the arm got caught on something.
