m=0; while [ -e /tmp/suivi ]; do u=$(free -m | awk 'NR==2{print $3}'); [ $u -gt $m ] && m=$u; echo "pic $m Mo" > pic.txt; sleep 1; done
