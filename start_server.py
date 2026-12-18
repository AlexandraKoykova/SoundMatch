"""Run the web service and its independent queue worker on one Render instance.

For a larger production deployment, run Gunicorn and the management command
in separate services instead. This entry point is intended for POSIX hosts.
"""
import os
import signal
import subprocess
import sys
import time


def main():
    subprocess.run([sys.executable, 'manage.py', 'migrate', '--noinput'], check=True)
    if os.getenv('SEED_DEMO', '').lower() in {'true', '1', 'yes'}:
        subprocess.run([sys.executable, 'manage.py', 'seed_demo'], check=True)

    processes = []
    stopping = False

    def stop(signum, frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    commands = [
        [sys.executable, '-m', 'gunicorn', 'sound_match.wsgi:application',
         '--bind', f"0.0.0.0:{os.getenv('PORT', '8000')}", '--workers', '2',
         '--access-logfile', '-', '--no-control-socket'],
        [sys.executable, 'manage.py', 'process_booking_notifications'],
    ]
    try:
        for command in commands:
            processes.append(subprocess.Popen(command))
        while not stopping:
            for process in processes:
                code = process.poll()
                if code is not None:
                    # Restart the entire service when either child unexpectedly exits.
                    return code or 1
            time.sleep(1)
        return 0
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=25)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == '__main__':
    sys.exit(main())
