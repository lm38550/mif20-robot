FILES="main.py"
IP="10.42.0.27"
DESTINATION_FOLDER="~/code"

sshpass -p "maker" scp "$FILES" "robot@$IP:$DESTINATION_FOLDER"
