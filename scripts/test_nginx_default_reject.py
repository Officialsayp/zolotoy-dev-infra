#!/usr/bin/env python3
"""Exercise the reviewed default-reject snippet on an isolated loopback Nginx."""
import hashlib
import os
from pathlib import Path
import socket
import ssl
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SNIPPET = ROOT / "config/nginx/default-reject.conf"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def fixture_snippet(http_port, tls_port):
    original = SNIPPET.read_text(encoding="utf-8")
    print("Template SHA-256:", hashlib.sha256(original.encode()).hexdigest())
    replacements = {
        "listen 80 default_server;": f"listen 127.0.0.1:{http_port} default_server;",
        "listen [::]:80 default_server;": f"listen [::1]:{http_port} default_server;",
        "listen 443 ssl default_server;": f"listen 127.0.0.1:{tls_port} ssl default_server;",
        "listen [::]:443 ssl default_server;": f"listen [::1]:{tls_port} ssl default_server;",
    }
    for old, new in replacements.items():
        require(original.count(old) == 1, "Unexpected listener in reviewed snippet: " + old)
        original = original.replace(old, new)
    # No production listener may survive the fixture transformation.
    listeners = [line.strip() for line in original.splitlines() if line.strip().startswith("listen ")]
    require(sorted(listeners) == sorted(replacements.values()), "Fixture must bind only loopback")
    return original


def request(ip, port_number, host, path="/", tls=None, sni=None):
    raw = socket.create_connection((ip, port_number), timeout=3)
    with (tls.wrap_socket(raw, server_hostname=sni) if tls else raw) as conn:
        header = "" if host is None else "Host: " + host + "\r\n"
        version = "1.0" if host is None else "1.1"
        conn.sendall(f"GET {path} HTTP/{version}\r\n{header}Connection: close\r\n\r\n".encode())
        data = bytearray()
        while len(data) < 65536:
            chunk = conn.recv(8192)
            if not chunk:
                break
            data.extend(chunk)
        require(len(data) < 65536, "Unexpected response size")
    status = int(data.split(b" ", 2)[1])
    body = bytes(data.split(b"\r\n\r\n", 1)[1])
    return status, body


def rejected_tls(ip, tls_port, sni, cert):
    # Negative test: trust the fixture certificate, but do not require a hostname
    # match. We must observe the server's TLS alert, not a client name mismatch.
    address = f"[{ip}]:{tls_port}" if ":" in ip else f"{ip}:{tls_port}"
    args = ["openssl", "s_client", "-connect", address, "-CAfile", str(cert),
            "-verify_return_error", "-min_protocol", "TLSv1.2"]
    args += ["-noservername"] if sni is None else ["-servername", sni]
    result = subprocess.run(args, input="", text=True, capture_output=True, timeout=6)
    require(result.returncode != 0 and
            ("unrecognized name" in result.stderr.lower() or "alert number 112" in result.stderr.lower()),
            "Expected TLS unrecognized_name alert for " + str(sni))


def main():
    require(os.geteuid() != 0, "Fixture must not run as root")
    with tempfile.TemporaryDirectory(prefix="nginx-default-reject-") as directory:
        p = Path(directory)
        cert, key = p / "fixture.crt", p / "fixture.key"
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt",
             "ec_paramgen_curve:prime256v1", "-nodes", "-days", "1",
             "-subj", "/CN=a.fixture.invalid", "-addext",
             "subjectAltName=DNS:a.fixture.invalid,DNS:b.fixture.invalid",
             "-keyout", str(key), "-out", str(cert)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
        )
        hp, tp = port(), port()
        while tp == hp:
            tp = port()
        (p / "default-reject.conf").write_text(fixture_snippet(hp, tp), encoding="utf-8")
        conf = f"""worker_processes 1;
pid {p}/nginx.pid;
error_log {p}/error.log notice;
daemon off;
events {{ worker_connections 64; }}
http {{
 access_log off;
 client_body_temp_path {p}/client;
 proxy_temp_path {p}/proxy;
 fastcgi_temp_path {p}/fastcgi;
 uwsgi_temp_path {p}/uwsgi;
 scgi_temp_path {p}/scgi;
 ssl_protocols TLSv1.2 TLSv1.3;
 include {p}/default-reject.conf;
"""
        for host, label in [("a.fixture.invalid", "A"), ("b.fixture.invalid", "B")]:
            conf += f"""
 server {{
  listen 127.0.0.1:{hp}; listen [::1]:{hp};
  server_name {host};
  location ^~ /.well-known/acme-challenge/ {{ return 200 "ACME-{label}"; }}
  location / {{ return 308 https://{host}$request_uri; }}
 }}
 server {{
  listen 127.0.0.1:{tp} ssl; listen [::1]:{tp} ssl;
  http2 on;
  server_name {host};
  ssl_certificate {cert};
  ssl_certificate_key {key};
  location / {{ return 200 "SITE-{label}"; }}
 }}
"""
        conf += f"""
 server {{
  listen 127.0.0.1:{hp}; listen [::1]:{hp};
  server_name retired.fixture.invalid; return 410;
 }}
 server {{
  listen 127.0.0.1:{tp} ssl; listen [::1]:{tp} ssl;
  server_name retired.fixture.invalid; ssl_reject_handshake on; return 410;
 }}
}}
"""
        cfg = p / "nginx.conf"
        cfg.write_text(conf, encoding="utf-8")
        args = ["nginx", "-p", str(p) + "/", "-c", str(cfg), "-e", str(p / "error.log")]
        subprocess.run(args + ["-t"], check=True, timeout=10)
        proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                require(proc.poll() is None, "Fixture Nginx exited")
                try:
                    with socket.create_connection(("127.0.0.1", hp), timeout=0.2):
                        pass
                    break
                except OSError:
                    time.sleep(0.05)
            else:
                raise RuntimeError("Fixture Nginx did not start")

            trusted = ssl.create_default_context(cafile=str(cert))
            trusted.minimum_version = ssl.TLSVersion.TLSv1_2
            require(trusted.verify_mode == ssl.CERT_REQUIRED and trusted.check_hostname,
                    "TLS certificate and hostname verification must remain enabled")
            count = 0
            for ip in ("127.0.0.1", "::1"):
                cases = [
                    ("known HTTP", "a.fixture.invalid", "/", 308, None),
                    ("known ACME", "a.fixture.invalid", "/.well-known/acme-challenge/fixture", 200, b"ACME-A"),
                    ("unknown HTTP", "unknown.fixture.invalid", "/", 404, None),
                    ("unknown ACME", "unknown.fixture.invalid", "/.well-known/acme-challenge/fixture", 404, None),
                    ("no Host", None, "/", 404, None),
                    ("retired HTTP", "retired.fixture.invalid", "/", 410, None),
                ]
                for label, host, path, expected, expected_body in cases:
                    status, body = request(ip, hp, host, path)
                    require(status == expected, f"{ip} {label}: {status}")
                    if expected_body is not None:
                        require(body == expected_body, "Wrong ACME body")
                    if expected in (404, 410):
                        require(b"SITE-" not in body and b"ACME-" not in body, "Unexpected site body")
                    count += 1
                for host, label in [("a.fixture.invalid", b"SITE-A"), ("b.fixture.invalid", b"SITE-B")]:
                    require(request(ip, tp, host, tls=trusted, sni=host) == (200, label),
                            "Known TLS route changed")
                    count += 1
                for sni in ("unknown.fixture.invalid", "retired.fixture.invalid", None):
                    rejected_tls(ip, tp, sni, cert)
                    count += 1
                status, body = request(ip, tp, "unknown.fixture.invalid", tls=trusted, sni="a.fixture.invalid")
                require(status == 404 and b"SITE-" not in body, "Unknown Host returned known site")
                count += 1
                status, body = request(ip, tp, "retired.fixture.invalid", tls=trusted, sni="a.fixture.invalid")
                require(status == 410 and b"SITE-" not in body, "Retired Host routing changed")
                count += 1
                # Preserve known-to-known Host routing; this is not an SNI/Host equality policy.
                require(request(ip, tp, "b.fixture.invalid", tls=trusted, sni="a.fixture.invalid") == (200, b"SITE-B"),
                        "Known-to-known Host routing changed")
                count += 1
                print(ip, "14 routing and TLS checks passed")
            result = subprocess.check_output(
                ["curl", "--disable", "--noproxy", "*", "--max-time", "5", "--http2",
                 "--cacert", str(cert), "--resolve", f"a.fixture.invalid:{tp}:127.0.0.1",
                 "-sS", "-o", "/dev/null", "-w", "%{http_code} %{http_version} %{ssl_verify_result}",
                 f"https://a.fixture.invalid:{tp}/"], text=True, timeout=8,
            )
            require(result == "200 2 0", "HTTP/2 or TLS verification regressed: " + result)
            print(f"PASS: {count} IPv4/IPv6 routing/TLS checks and one HTTP/2 check")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)


if __name__ == "__main__":
    main()
