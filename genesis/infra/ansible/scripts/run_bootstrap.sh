#!/bin/bash

# Usage: ./run_bootstrap.sh <pi_username> <pi_ip> <path_to_public_ssh_key> <new_hostname>

PI_USER=$1
PI_IP=$2
PUBLIC_SSH_KEY=$3
NEW_HOSTNAME=$4

# SSH into the Raspberry Pi and run the bootstrap commands with error handling
ssh ${PI_USER}@${PI_IP} << EOF
  set -e

  echo "Updating and upgrading the system..."
  sudo apt update && sudo apt upgrade -y

  echo "Setting hostname..."
  sudo hostnamectl set-hostname ${NEW_HOSTNAME}

  echo "Installing necessary packages..."
  sudo apt install -y python3 python3-pip

  echo "Enabling and starting SSH..."
  sudo systemctl enable ssh
  sudo systemctl start ssh

  echo "Configuring SSH keys..."
  mkdir -p ~/.ssh
  echo "${PUBLIC_SSH_KEY}" >> ~/.ssh/authorized_keys
  chmod 600 ~/.ssh/authorized_keys

  echo "Creating and configuring ansible user..."
  sudo adduser --disabled-password --gecos "" ansible
  sudo usermod -aG sudo ansible
  sudo mkdir -p /home/ansible/.ssh
  sudo cp ~/.ssh/authorized_keys /home/ansible/.ssh/
  sudo chown -R ansible:ansible /home/ansible/.ssh
  sudo chmod 700 /home/ansible/.ssh
  sudo chmod 600 /home/ansible/.ssh/authorized_keys

  echo "Bootstrap complete. You can now run Ansible playbooks."
EOF

if [ $? -ne 0 ]; then
  echo "Bootstrap failed for ${PI_IP}"
  exit 1
fi

echo "Bootstrap successful for ${PI_IP}"
