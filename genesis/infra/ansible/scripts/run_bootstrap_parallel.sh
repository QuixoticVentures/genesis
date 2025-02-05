#!/bin/bash

# Usage: ./run_bootstrap_parallel.sh <path_to_csv>

CSV_FILE=$1
PUBLIC_SSH_KEY=$2

while IFS=, read -r pi_user pi_ip new_hostname
do
  ./run_bootstrap.sh $pi_user $pi_ip $PUBLIC_SSH_KEY $new_hostname &
done < $CSV_FILE

wait
echo "All bootstrap scripts completed."
