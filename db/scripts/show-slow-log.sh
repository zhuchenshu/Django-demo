#!/usr/bin/env bash
set -euo pipefail

docker exec task-demo-mysql \
  sh -c "tail -n 120 /var/lib/mysql/slow.log" \
  || echo "Could not read slow log. Is the MySQL container running?"
