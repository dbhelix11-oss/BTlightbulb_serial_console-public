#!/usr/bin/env python3
"""Live-view + logging tool for reading a device's UART debug console.

Usage:
    python3 serial_logger.py /dev/ttyUSB0 --baud 115200
"""

import argparse
import datetime
import os
import sys

import serial


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("port", help="Serial device, e.g. /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate (default 115200)")
    parser.add_argument(
        "--logdir",
        default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs"),
        help="Directory to write session logs into (default: ../logs)",
    )
    parser.add_argument(
        "--raw",
        action="store_true",
        help="Don't prefix timestamps on the live terminal view (log file is still timestamped)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.logdir, exist_ok=True)

    session_name = datetime.datetime.now().strftime("session_%Y%m%d_%H%M%S.log")
    log_path = os.path.join(args.logdir, session_name)

    try:
        ser = serial.Serial(args.port, args.baud, timeout=1)
    except serial.SerialException as e:
        print(f"Failed to open {args.port} at {args.baud} baud: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Connected to {args.port} @ {args.baud} baud")
    print(f"Logging to {log_path}")
    print("Press Ctrl-C to stop.\n")

    buf = b""
    with open(log_path, "a", buffering=1) as logf:
        try:
            while True:
                chunk = ser.read(ser.in_waiting or 1)
                if not chunk:
                    continue
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    text = line.decode("utf-8", errors="replace").rstrip("\r")
                    ts = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
                    logf.write(f"[{ts}] {text}\n")
                    if args.raw:
                        print(text)
                    else:
                        print(f"[{ts}] {text}")
        except KeyboardInterrupt:
            print("\nStopped.")
        finally:
            ser.close()


if __name__ == "__main__":
    main()
