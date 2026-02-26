## This was created by GenAI, with slight editting to correclty record timing and results. I understand all that was written.

# Concurrent Image Downloader

A Python program that downloads images from [Lorem Picsum](https://picsum.photos/) using both serial and parallel execution, with retry logic, timeout handling, thread-safe logging, and a live progress monitor.

---

## The Problem

Downloading files one at a time is slow. If you need to download 100 images, a serial approach must wait for each request to complete before starting the next. This program solves that by downloading images concurrently using threads, significantly reducing total execution time.

The challenge is that concurrency introduces new problems — multiple threads writing to the same log file at the same time, shared counters being updated simultaneously, and the need to handle failures gracefully without crashing the whole program.

---

## Setup

**Requirements:** Python 3.x (no external libraries required — uses the standard library only)

```bash
# Clone or download the project, then navigate to the directory
cd image-downloader

# No pip install needed
```

---

## How to Run

```bash
python downloader.py
```

By default, the program runs the **parallel downloader**. To switch to serial, edit the bottom of the file:

```python
if __name__ == '__main__':
    url_list = generate_urls()

    serial_downloader(url_list)    # uncomment to run serial
    # parallel_downloader(url_list) # comment out parallel
```

**Configurable settings at the top of the file:**

| Variable   | Default | Description                        |
|------------|---------|------------------------------------|
| `n_images` | `100`   | Number of images to download       |
| `workers`  | `5`     | Number of parallel threads         |
| `retries`  | `3`     | Max retry attempts per failed image|

---

## Serial vs Parallel

### Serial
Downloads images one at a time in a simple `for` loop. Each download must fully complete before the next begins. Safe and simple, but slow — most of the time is spent waiting for network responses.

```
Image 1 ──────────► Image 2 ──────────► Image 3 ──────────► ...
```

### Parallel
Uses `ThreadPoolExecutor` to run multiple downloads at the same time. While one thread is waiting for a server response, other threads can be downloading their own images. With 5 workers, roughly 5 images are in-flight at any given time.

```
Thread 1: Image 1 ──────────►
Thread 2: Image 2 ──────────►
Thread 3: Image 3 ──────────►
Thread 4: Image 4 ──────────►
Thread 5: Image 5 ──────────►
```

**Why threads and not processes?** Downloading images is I/O-bound — the bottleneck is waiting for the network, not CPU computation. Threads are well suited for I/O-bound work because they release the GIL while waiting. Multiprocessing would add overhead without meaningful benefit here.

---

## Performance Results

Tested on 100 images with 5 parallel workers:

| Method   | Time      |
|----------|-----------|
| Serial   | ~30s   |
| Parallel | ~5s   |

Parallel execution is roughly **4–5x faster**. The speedup isn't perfectly linear (5 workers → 5x) due to network variability and overhead from thread management.

---

## Design Decisions

### Thread-Safe Logging (`log_lock`)
Multiple threads write to `logger.txt` simultaneously. Without a lock, their writes can interleave, producing garbled log entries. A `threading.Lock()` forces threads to take turns writing, so each entry is written completely before the next begins.

### Retry Logic
Network requests can fail intermittently. Rather than marking an image as failed on the first error, the program retries up to 3 times, logging each attempt (`RETRY 1`, `RETRY 2`). Only after all attempts are exhausted is it logged as `FAILED`.

### Timeout Handling
A request that hangs indefinitely would block a thread forever. `TimeoutError` is caught separately from other exceptions and returns immediately without retrying — a server that's already hanging is unlikely to respond on a retry.

### Thread-Safe Progress Counter
The `completed` counter is shared across all threads. Without a lock, two threads could read the same value, both increment it, and write the same number twice — losing a count. `progress_lock` ensures increments and prints are atomic. The `\r` character overwrites the same terminal line to create a live updating display without flooding the console.

### Bare `except` → `except Exception as e`
The original code used bare `except:` which catches everything including `KeyboardInterrupt` and `SystemExit`, making the program impossible to interrupt. Using `except Exception as e` catches only real errors and also captures the error message for logging.

---

## Log Format

All download events are recorded in `logger.txt`:

```
2026-03-01 10:15:22 | https://picsum.photos/100 | image1.jpg | SUCCESS
2026-03-01 10:15:23 | https://picsum.photos/101 | image2.jpg | RETRY 1
2026-03-01 10:15:24 | https://picsum.photos/101 | image2.jpg | RETRY 2
2026-03-01 10:15:25 | https://picsum.photos/101 | image2.jpg | FAILED
2026-03-01 10:15:23 | https://picsum.photos/102 | image3.jpg | TIMEOUT
```
