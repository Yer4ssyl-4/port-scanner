import argparse
import socket
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

MAX_THREADS = 100
DEFAULT_THREADS = 50
DEFAULT_TIMEOUT = 1.0

COMMON_PORTS = {
    21: "ftp",
    22: "ssh",
    23: "telnet",
    25: "smtp",
    53: "dns",
    80: "http",
    110: "pop3",
    143: "imap",
    443: "https",
    3306: "mysql",
    3389: "rdp",
    5432: "postgresql",
    8080: "http-proxy",
    9929: "nping-echo",
    31337: "elite",
}

print_lock = threading.Lock()
open_ports = []


def get_service_name(port):
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return COMMON_PORTS.get(port, "Unknown")


def scan_port(ip, port, timeout):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((ip, port))
    except OSError:
        return
    finally:
        sock.close()
    service = get_service_name(port)
    with print_lock:
        open_ports.append((port, service))
        print(f"  [+] {port:<7}{'open':<8}{service}")


def parse_port_range(text):
    try:
        if "-" in text:
            start, end = text.split("-", 1)
            start, end = int(start), int(end)
        else:
            start = end = int(text)
    except ValueError:
        raise ValueError(f"Invalid port range: '{text}'. Use a format like 1-1024.")
    if not (1 <= start <= end <= 65535):
        raise ValueError("Ports must be between 1 and 65535 and start must not exceed end.")
    return start, end


def resolve_target(target):
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        raise ValueError(f"Could not resolve host: '{target}'.")


def parse_args():
    parser = argparse.ArgumentParser(description="Multi-threaded TCP port scanner")
    parser.add_argument("target", nargs="?", help="Target hostname or IP (e.g. scanme.nmap.org)")
    parser.add_argument("ports", nargs="?", help="Port range (e.g. 1-1024)")
    parser.add_argument("-t", "--threads", type=int, default=DEFAULT_THREADS,
                        help=f"Number of threads (1-{MAX_THREADS}, default {DEFAULT_THREADS})")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT,
                        help=f"Connection timeout in seconds (default {DEFAULT_TIMEOUT})")
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        target = args.target or input("Enter target (hostname or IP): ").strip()
        port_text = args.ports or input("Enter port range (e.g. 1-1024): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n[!] No input provided.")
        sys.exit(1)
    threads = max(1, min(args.threads, MAX_THREADS))

    try:
        start_port, end_port = parse_port_range(port_text)
        ip = resolve_target(target)
    except ValueError as error:
        print(f"[!] Error: {error}")
        sys.exit(1)

    print("-" * 50)
    print(f"Target    : {target} ({ip})")
    print(f"Ports     : {start_port}-{end_port}")
    print(f"Threads   : {threads}")
    print(f"Timeout   : {args.timeout}s")
    print(f"Started   : {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    print(f"  {'PORT':<7}{'STATE':<8}SERVICE")

    start_time = time.time()
    try:
        with ThreadPoolExecutor(max_workers=threads) as executor:
            for port in range(start_port, end_port + 1):
                executor.submit(scan_port, ip, port, args.timeout)
    except KeyboardInterrupt:
        print("\n[!] Scan interrupted by user.")
        sys.exit(1)
    elapsed = time.time() - start_time

    print("-" * 50)
    print("Scan summary (sorted):")
    if open_ports:
        for port, service in sorted(open_ports):
            print(f"  {port:<7}{'open':<8}{service}")
    else:
        print("  No open ports found.")
    print("-" * 50)
    print(f"Open ports: {len(open_ports)} / {end_port - start_port + 1} scanned")
    print(f"Scan completed in {elapsed:.2f} seconds")


if __name__ == "__main__":
    main()
