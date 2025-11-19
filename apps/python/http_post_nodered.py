import argparse, os, time, json, requests
from duma.generator import generate_duma   # <- aquí importas

def main():
    ap = argparse.ArgumentParser(description="Enviar payload dUMA a Node-RED por HTTP")
    ap.add_argument("--url", "-u", default=os.getenv("NR_URL", "http://localhost:1880/datos"))
    ap.add_argument("--interval", "-i", type=float, default=1.0, help="segundos entre envíos (0 = una sola vez)")
    ap.add_argument("--count", "-n", type=int, default=0, help="cantidad de envíos (0 = infinito)")
    args = ap.parse_args()

    sess = requests.Session()
    sent = 0
    try:
        while True:
            payload = generate_duma()
            r = sess.post(args.url, json=payload, timeout=5)
            print(f"[HTTP] {r.status_code} -> {payload}")
            sent += 1
            if args.interval <= 0 or (args.count and sent >= args.count):
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()