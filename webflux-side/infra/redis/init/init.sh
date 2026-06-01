for i in $(seq 1 100); do
  docker exec perf-redis redis-cli SETNX "user:$i" "name-$i"
done