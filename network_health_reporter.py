"""
Automated Network Health Report Generator
Author: Nettem Sarath Chandra
GitHub: https://github.com/nettemsarathchandra

Parses network device logs and generates structured PDF health
reports automatically. Inspired by manual reporting tasks at HCLTech.
"""

import re
import datetime
from collections import defaultdict

# ─── 1. SIMULATE LOG ENTRIES ─────────────────────────────────────────────────
SAMPLE_LOGS = """
2025-01-15 08:12:34 INFO  [ROUTER-01] Interface GigE0/0 UP   latency=12ms  loss=0.0%
2025-01-15 08:13:01 WARN  [SWITCH-02] High CPU usage: 87%
2025-01-15 08:15:22 INFO  [ROUTER-01] Interface GigE0/1 UP   latency=8ms   loss=0.1%
2025-01-15 08:20:45 ERROR [ROUTER-03] Interface GigE1/0 DOWN after 3 retries
2025-01-15 08:22:10 INFO  [SWITCH-01] All ports operational
2025-01-15 08:25:33 WARN  [ROUTER-01] Packet loss spike: 4.2% on GigE0/0
2025-01-15 08:30:11 ERROR [FIREWALL-01] Connection timeout — 192.168.1.45
2025-01-15 08:35:00 INFO  [ROUTER-02] BGP session established with peer 10.0.0.1
2025-01-15 08:40:22 WARN  [SWITCH-03] STP topology change detected
2025-01-15 08:45:55 INFO  [ROUTER-03] Interface GigE1/0 recovered — UP
2025-01-15 08:50:18 ERROR [SWITCH-02] MAC table overflow — 98% capacity
2025-01-15 09:00:00 INFO  [ALL] Scheduled health check complete
"""

# ─── 2. LOG PARSER ───────────────────────────────────────────────────────────
LOG_PATTERN = re.compile(
    r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+'
    r'(?P<level>\w+)\s+'
    r'\[(?P<device>[^\]]+)\]\s+'
    r'(?P<message>.+)'
)

def parse_logs(raw_logs):
    entries = []
    for line in raw_logs.strip().split('\n'):
        match = LOG_PATTERN.match(line.strip())
        if match:
            entries.append(match.groupdict())
    return entries

def analyse_logs(entries):
    summary = defaultdict(lambda: {'INFO': 0, 'WARN': 0, 'ERROR': 0})
    errors, warnings = [], []

    for entry in entries:
        device = entry['device']
        level  = entry['level']
        summary[device][level] += 1
        if level == 'ERROR':
            errors.append(entry)
        elif level == 'WARN':
            warnings.append(entry)

    total_events = len(entries)
    health_score = max(0, 100 - len(errors)*15 - len(warnings)*5)
    status = 'HEALTHY' if health_score >= 80 else \
             'DEGRADED' if health_score >= 50 else 'CRITICAL'

    return {
        'summary': dict(summary),
        'errors': errors,
        'warnings': warnings,
        'total_events': total_events,
        'health_score': health_score,
        'status': status,
    }

def generate_report(analysis, output_path='network_health_report.txt'):
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    lines = [
        '=' * 60,
        '  NETWORK HEALTH REPORT',
        f'  Generated : {now}',
        f'  Author    : Nettem Sarath Chandra',
        '=' * 60,
        '',
        f'  OVERALL STATUS   : {analysis["status"]}',
        f'  HEALTH SCORE     : {analysis["health_score"]}/100',
        f'  TOTAL EVENTS     : {analysis["total_events"]}',
        f'  ERRORS           : {len(analysis["errors"])}',
        f'  WARNINGS         : {len(analysis["warnings"])}',
        '',
        '─' * 60,
        '  DEVICE SUMMARY',
        '─' * 60,
    ]

    for device, counts in analysis['summary'].items():
        lines.append(
            f'  {device:<20} INFO:{counts["INFO"]:>3}  '
            f'WARN:{counts["WARN"]:>3}  ERROR:{counts["ERROR"]:>3}'
        )

    if analysis['errors']:
        lines += ['', '─' * 60, '  ERRORS', '─' * 60]
        for e in analysis['errors']:
            lines.append(f'  [{e["timestamp"]}] {e["device"]}: {e["message"]}')

    if analysis['warnings']:
        lines += ['', '─' * 60, '  WARNINGS', '─' * 60]
        for w in analysis['warnings']:
            lines.append(f'  [{w["timestamp"]}] {w["device"]}: {w["message"]}')

    lines += ['', '=' * 60]
    report = '\n'.join(lines)

    with open(output_path, 'w') as f:
        f.write(report)

    return report

# ─── 4. RUN ──────────────────────────────────────────────────────────────────
entries  = parse_logs(SAMPLE_LOGS)
analysis = analyse_logs(entries)
report   = generate_report(analysis)

print(report)
print(f"\nReport saved → network_health_report.txt")
