# Multi-Threaded Port Scanner

A command-line TCP port scanner written in Python. It finds open TCP ports on a target host, maps each open port to its standard service name and uses a thread pool to scan many ports concurrently.

> **Ethical use:** this tool must only be run against hosts that explicitly allow scanning: the official test server `scanme.nmap.org`, and the additional test targets approved for this project: `subuartek.com.tr`, `testphp.vulnweb.com` and `testasp.vulnweb.com`. Scanning corporate networks, third-party websites or any host without permission is forbidden. The thread count is capped at 100 to avoid overloading the servers.

## Completed Levels

| Level | Requirement | Status |
|-------|-------------|--------|
| Core | Takes target and port range from the user (arguments or interactive input) | Done |
| Core | TCP connection attempt for every port in the range | Done |
| Core | Open ports listed in a clean table | Done |
| Core | Socket timeout and socket closed after every attempt | Done |
| Core | Invalid host / IP / port range handled without crashing | Done |
| + | Service name for each open port via `socket.getservbyport()` with a dict fallback | Done |
| + | Unknown ports (`OSError`) labelled `Unknown` | Done |
| Bonus | Multi-threaded scanning with `concurrent.futures.ThreadPoolExecutor` | Done |
| Bonus | Thread-safe output and result list with `threading.Lock` | Done |
| Bonus | Total scan time measured with `time` and printed at the end | Done |

## Requirements

- Python 3.8 or newer
- No third-party packages (standard library only)

## Usage

```bash
python port_scanner.py scanme.nmap.org 1-1024
```

Other approved test targets:

```bash
python port_scanner.py testphp.vulnweb.com 1-1024
python port_scanner.py testasp.vulnweb.com 1-1024
python port_scanner.py subuartek.com.tr 1-1024
```

Interactive mode (the program asks for the target and range):

```bash
python port_scanner.py
```

Custom thread count and timeout:

```bash
python port_scanner.py scanme.nmap.org 1-1024 --threads 50 --timeout 1
```

| Option | Description | Default |
|--------|-------------|---------|
| `target` | Hostname or IP address | asked interactively |
| `ports` | Port range such as `1-1024` or a single port such as `80` | asked interactively |
| `-t`, `--threads` | Number of worker threads (1-100) | 50 |
| `--timeout` | Connection timeout in seconds | 1.0 |

## How It Works

1. The target name is resolved to an IP address with `socket.gethostbyname()`. A failed lookup prints an error and exits cleanly.
2. A `ThreadPoolExecutor` submits one `scan_port` task for every port in the range.
3. Each task creates a TCP socket, sets a timeout and calls `connect()`. A successful connection means the port is open. The socket is always closed.
4. Open ports get a service name from `socket.getservbyport()`; if it raises `OSError`, a built-in dictionary is checked, and otherwise the port is labelled `Unknown`.
5. Printing and appending to the shared result list happen inside a `threading.Lock` so output lines never mix.
6. After all threads finish, a sorted summary and the total scan time are printed.

## Example Output

Real scan outputs against `scanme.nmap.org` and the other approved test targets are stored in the [`results`](results) folder. Output format:

```
--------------------------------------------------
Target    : scanme.nmap.org (45.33.32.156)
Ports     : 1-1024
Threads   : 50
Timeout   : 1.0s
--------------------------------------------------
  PORT   STATE   SERVICE
  [+] 22     open    ssh
  [+] 80     open    http
--------------------------------------------------
Scan summary (sorted):
  22     open    ssh
  80     open    http
--------------------------------------------------
Open ports: 2 / 1024 scanned
Scan completed in 21.40 seconds
```

Note: on the network used for testing, outgoing connections to `scanme.nmap.org` and `testphp.vulnweb.com` were blocked (`Test-NetConnection scanme.nmap.org -Port 80` returned `TcpTestSucceeded : False`), so those scans show no open ports. The scan of `testasp.vulnweb.com` on the same network correctly found port 80 (http) open, which confirms the scanner works.

Not (Türkçe): Testlerin yapıldığı ağda `scanme.nmap.org` ve `testphp.vulnweb.com` adreslerine giden bağlantılar engellendi (`Test-NetConnection scanme.nmap.org -Port 80` komutu `TcpTestSucceeded : False` sonucunu verdi), bu yüzden bu taramalarda açık port görünmüyor. Aynı ağda yapılan `testasp.vulnweb.com` taramasında 80 (http) portu doğru şekilde açık olarak bulundu; bu da tarayıcının düzgün çalıştığını gösteriyor.

Error handling examples:

```
[!] Error: Could not resolve host: 'invalid.host.zzz'.
[!] Error: Invalid port range: 'abc'. Use a format like 1-1024.
```
