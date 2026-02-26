import urllib.request
import time
import concurrent.futures 
import threading
from datetime import datetime

base_url = "https://picsum.photos/"
base_output_file = "image"
n_images = 100 # This is the number of images to download
workers = 5
retries = 3

log_file = "logger.txt"

def log(status, url, filename):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("logger.txt", "a") as f:
        f.write(f"{timestamp} | {url} | {filename} | {status}\n")

def generate_urls():

    url_list = []

    for i in range(100, 100 + n_images):

        url = f"{base_url}{i}" # Have to attach the appropiate number to end of base url
        url_list.append(url)
    
    return url_list

def download_image(u, i):
        filename = f"image{i}.jpg"

        for attempt in range(1, retries + 1):

            try:
                urllib.request.urlretrieve(u, filename )
                log("SUCCESS", u, filename)
                return 1 # this is to count the successes
            except TimeoutError:
                log("TIMEOUT", u, filename)
                return 0 # to count as a failure
            except Exception as e:
                if attempt < retries:
                    log(f"RETRY {attempt}", u, filename)
                else:
                    log("FAILED", u, filename)
                    return 0 # to count as a failure

def serial_downloader(url_list):

    successful = 0
    start = time.perf_counter()

    for i, u in enumerate( url_list ):
        successful += download_image(u, i)

    print("Finished Downloading")
    end = time.perf_counter()

    print(f"Total Execution Time: {end - start} second(s)")
    print(f"Total Successful Downloads: {successful} / {n_images}")


def parallel_downloader(url_list):
    
    successful = 0
    start = time.perf_counter()

    index_list = range(1, len(url_list)+1) #gets a list from 1-100 to put into executor

    with concurrent.futures.ThreadPoolExecutor(workers) as executor:
        results = executor.map(download_image, url_list, index_list) #results will be a binary list - 1 for success, 0 for failure
        successful = sum(results)

    print("Finished Downloading")
    end = time.perf_counter()

    print(f"Total Execution Time: {end - start} second(s)")
    print(f"Total Successful Downloads: {successful} / {n_images}")


if __name__=='__main__':
    url_list = generate_urls()

    # serial_downloader(url_list)

    parallel_downloader(url_list)



