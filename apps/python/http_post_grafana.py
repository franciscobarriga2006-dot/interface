import os, sys, time, argparse
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

# CAMBIO: ahora importas desde duma_generator (módulo plano)
from duma.generator import generate_duma


def _must(name: str) -> str:
    v = os.getenv(name, "").strip()
    if not v:
        print(f"[ERROR] Falta variable de entorno: {name}")
        sys.exit(1)
    return v


def send_once(write_api, measurement: str, tag_source: str | None, bucket: str):
    d = generate_duma()

    p = (
        Point(measurement)
        .time(time.time_ns(), WritePrecision.NS)
        # tag opcional para distinguir fuentes (simulador, real, etc.)
        .tag("source", tag_source or "simulator")
        .field("te",  float(d["te"]))
        .field("hr",  int(d["hr"]))
        .field("pa",  float(d["pa"]))
        .field("p01", float(d["p01"]))
        .field("p25", float(d["p25"]))
        .field("p10", float(d["p10"]))
        .field("h03", int(d["h03"]))
        .field("h05", int(d["h05"]))
        .field("h01", int(d["h01"]))
        .field("h25", int(d["h25"]))
        .field("h50", int(d["h50"]))
        .field("h10", int(d["h10"]))
    )

    write_api.write(bucket=bucket, record=p)
    print("InfluxDB write OK:", d)


def main():
    parser = argparse.ArgumentParser(
        description="Generador dUMA → InfluxDB (para Grafana)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "-i", "--interval",
        type=float,
        default=float(os.getenv("DUMA_INTERVAL", "1.0")),
        help="segundos entre envíos; 0 = una sola vez",
    )
    parser.add_argument(
        "--measurement",
        default=os.getenv("INFLUX_MEASUREMENT", "sensores"),
        help="measurement donde se escriben los datos"
    )
    parser.add_argument(
        "--tag-source",
        default=os.getenv("DUMA_TAG_SOURCE", "simulator"),
        help="valor para la tag 'source'"
    )

    args = parser.parse_args()

    url    = _must("INFLUX_URL")
    token  = _must("INFLUX_TOKEN")
    org    = _must("INFLUX_ORG")
    bucket = _must("INFLUX_BUCKET")

    with InfluxDBClient(url=url, token=token, org=org) as client:
        h = client.health()
        if getattr(h, "status", "fail").lower() != "pass":
            print("[ERROR] InfluxDB no saludable:", h)
            sys.exit(1)

        write_api = client.write_api(write_options=SYNCHRONOUS)

        try:
            if args.interval <= 0:
                send_once(write_api, args.measurement, args.tag_source, bucket)
                return

            while True:
                send_once(write_api, args.measurement, args.tag_source, bucket)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nDetenido por Ctrl+C")


if __name__ == "__main__":
    main()