#!/bin/zsh

# Navigate to the scripts directory
cd /Users/chuckbook/git/quixotic/misc/scripts

# Run brew update to ensure the latest packages are available
brew update

# Run brew upgrade
brew upgrade

# Print the current date and time to a log file
date >> /Users/chuckbook/git/quixotic/misc/scripts/brew_upgrade.log
