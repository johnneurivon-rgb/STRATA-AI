# Strata trajectory CSV format, version 1

The first Strata prototype accepts a UTF-8 CSV file with one row per sampled
robot state.

## Required columns

| Column | Meaning |
| --- | --- |
| `trajectory_id` | Non-empty identifier grouping rows into a trajectory |
| `timestamp_s` | Finite, non-negative timestamp in seconds |

At least one additional measurement column is required. Every measurement
column must contain a finite numeric value in every row. Examples include
`joint_position_1`, `joint_velocity_1`, or `gripper_position`.

## Example

```csv
trajectory_id,timestamp_s,joint_position_1,joint_position_2
pick-001,0.00,0.12,-0.20
pick-001,0.05,0.14,-0.18
pick-001,0.10,0.17,-0.15
place-001,0.00,-0.10,0.25
place-001,0.05,-0.08,0.22
```

Timestamps must strictly increase within each trajectory. Different
trajectories may each begin at zero, and rows from different trajectories may
be interleaved.

## Current validation boundary

Version 1 checks the file structure, identifiers, timestamp validity and
ordering, and whether measurements are finite numeric values.

It does **not** yet check robot-specific joint limits, velocity or acceleration
limits, collision/contact validity, coordinate-frame conventions, or whether
a trajectory is physically executable. Those checks need additional metadata
and robot-specific models; a successful v1 report must not be interpreted as
proof of physical realism or sim-to-real transfer.
