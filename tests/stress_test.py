import subprocess
import time
import threading

def run_main(window_title):
    print(f"Starting process for window: {window_title}")
    process = subprocess.Popen(["python3", "-m", "src.main", "--window", window_title], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    print(f"Finished process for window: {window_title}")
    if stdout:
        print(f"[STDOUT] {stdout.decode()}")
    if stderr:
        print(f"[STDERR] {stderr.decode()}")

def stress_test(num_processes):
    threads = []
    for i in range(num_processes):
        # In a real stress test, you would have multiple different window titles.
        # For this example, we'll just use the same one.
        window_title = f"Calculator_{i}"
        thread = threading.Thread(target=run_main, args=(window_title,))
        threads.append(thread)
        thread.start()
        time.sleep(0.2) # Stagger the starts a bit

    for thread in threads:
        thread.join()

if __name__ == "__main__":
    # This is an example of how to run the stress test.
    # You would need to have multiple windows open with the specified titles.
    # For example, you could open three calculator windows and name them
    # "Calculator_0", "Calculator_1", and "Calculator_2".
    stress_test(3)
