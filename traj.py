import asyncio
from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed


async def wait_until_altitude(drone, target_alt, tolerance=0.15):
    """Wait until drone reaches target altitude."""
    async for pos in drone.telemetry.position():
        rel_alt = pos.relative_altitude_m
        print(f" Altitude: {rel_alt:.2f} m", end="\r")
        if rel_alt >= target_alt - tolerance:
            print(f"\nReached target altitude: {rel_alt:.2f} m")
            return
        


async def main():
    drone = System()
    await drone.connect(system_address="udp://:14540")

    print("Connecting...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected!")
            break

    print("Arming…")
    await drone.action.arm()

    TAKEOFF_ALT = 2.5
    print(f"Takeoff to {TAKEOFF_ALT} m…")
    await drone.action.set_takeoff_altitude(TAKEOFF_ALT)
    await drone.action.takeoff()

    # Wait until altitude reached
    await wait_until_altitude(drone, TAKEOFF_ALT)

    print("\nStarting OFFBOARD mode…")
    # Must set an initial command before starting
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, 0)
    )
    await drone.offboard.start()

    # -------------------------------------------------------
    # 1) MOVE LEFT for 3 seconds (Body frame → vy = +)
    # -------------------------------------------------------
    print("Moving LEFT…")
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 1.0, 0, 0)
    )
    await asyncio.sleep(3.0)

    # Stop motion
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, 0)
    )
    await asyncio.sleep(1.0)

    # -------------------------------------------------------
    # 2) ROTATE 360° in place
    # -------------------------------------------------------
    print("Rotating 360 degrees…")
    rotation_speed = 15.0   # deg/sec
    duration = 360.0 / rotation_speed  # = 12 sec

    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, rotation_speed)
    )
    await asyncio.sleep(duration)

    # Stop rotation
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, 0)
    )
    await asyncio.sleep(1.0)

    # -------------------------------------------------------
    # 3) MOVE RIGHT for 6 seconds (Body frame → vy = +)
    # -------------------------------------------------------
    print("Moving LEFT…")
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, -1.0, 0, 0)
    )
    await asyncio.sleep(6.0)

    # Stop motion
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, 0)
    )
    await asyncio.sleep(1.0)

    # -------------------------------------------------------
    # 4) ROTATE 360° in place
    # -------------------------------------------------------
    print("Rotating 360 degrees…")
    rotation_speed = 15.0   # deg/sec
    duration = 360.0 / rotation_speed  # = 12 sec

    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, rotation_speed)
    )
    await asyncio.sleep(duration)

    # Stop rotation
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, 0)
    )
    await asyncio.sleep(1.0)

    # -------------------------------------------------------
    # 5) LAND
    # -------------------------------------------------------
    print("Landing…")
    await drone.offboard.stop()
    await drone.action.land()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
