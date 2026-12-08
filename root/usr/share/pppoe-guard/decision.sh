# Pure decision helpers. No network side effects.
# A result of unknown is deliberately not a failure.
classify_stack() {
 # $1=any positive result; $2=unknown; $3=ICMP groups; $4=TCP groups
 if [ "$1" = 1 ]; then echo healthy
 elif [ "$2" = 1 ]; then echo unknown
 elif [ "$3" -ge 2 ] && [ "$4" -ge 2 ]; then echo failed
 else echo unqualified; fi
}
choose_action() {
 # Safety predicates are collected immediately before this function.
 [ "$eligible" = 1 ] && [ "$seen_healthy" = 1 ] && [ "$locked" = 0 ] && [ "$now" -ge "$next_action" ] || { echo none; return; }
 if [ "$up" = false ] && [ "$pending" = false ] && [ "$native" = 1 ] && [ "$offline_age" -ge "$grace" ] && [ "$no_pppd" = 1 ] && [ "$native_evidence" = 1 ]; then
  echo native
 elif [ "$up" = true ] && [ "$pending" = false ] && [ "$stale" = 1 ] && [ "$online_age" -ge "$settle" ] && [ "$bad_rounds" -ge "$failures" ] && [ "$stack4" = failed ] && { [ "$stack6" = failed ] || [ "$stack6" = disabled ]; }; then
  echo stale
 else echo none; fi
}
