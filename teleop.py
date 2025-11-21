import asyncio
from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed
import sys, termios, tty


def get_key():
    tty.setraw(sys.stdin.fileno())
    key = sys.stdin.read(1)
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, termios.tcgetattr(sys.stdin))
    return key


async def wait_until_altitude(drone, target_alt, tolerance=0.2):
    while True:
        async for pos in drone.telemetry.position():
            rel_alt = pos.relative_altitude_m
            print(f" Altitude: {rel_alt:.2f} m", end="\r")
            if rel_alt >= (target_alt - tolerance):
                print(f"\nReached target altitude: {rel_alt:.2f} m")
                return
            break
        await asyncio.sleep(0.1)


async def main():
    drone = System()
    await drone.connect(system_address="udp://:14540")

    print("Waiting for connection...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected!")
            break

    print("Arming…")
    await drone.action.arm()

    TAKEOFF_ALT = 3.05   # 10 feet
    print(f"Takeoff to {TAKEOFF_ALT:.2f} m…")
    await drone.action.set_takeoff_altitude(TAKEOFF_ALT)
    await drone.action.takeoff()

    await wait_until_altitude(drone, TAKEOFF_ALT)

    print("\nStarting OFFBOARD mode...")
    await drone.offboard.set_velocity_body(
        VelocityBodyYawspeed(0, 0, 0, 0)
    )
    await drone.offboard.start()

    print("\nTeleop controls:")
    print("  W/S: forward/backward")
    print("  A/D: left/right")
    print("  I/K: up/down")
    print("  J/L: yaw left/right")
    print("  Q: land + quit\n")

    while True:
        key = get_key()

        # Default: stop movement each cycle
        vx = vy = vz = yaw = 0.0

        # One-shot motion commands
        if key == 'w': vx = 0.7
        elif key == 's': vx = -0.7

        elif key == 'a': vy = -0.7
        elif key == 'd': vy = 0.7

        elif key == 'i': vz = -0.5
        elif key == 'k': vz = 0.5

        elif key == 'j': yaw = -15.0    # degrees/sec (approx)
        elif key == 'l': yaw = 15.0

        elif key == 'q':
            print("\nLanding…")
            await drone.offboard.stop()
            await drone.action.land()
            return

        # Send motion for a short time
        await drone.offboard.set_velocity_body(
            VelocityBodyYawspeed(vx, vy, vz, yaw)
        )

        # Movement duration to make it visible
        await asyncio.sleep(0.25)

        # Stop the drone after movement
        await drone.offboard.set_velocity_body(
            VelocityBodyYawspeed(0, 0, 0, 0)
        )


if __name__ == "__main__":
    asyncio.run(main())
