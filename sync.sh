IP="10.42.0.27"
PASSWORD="maker"
DESTINATION_FOLDER="~/code"

# sshpass -p "$PASSWORD" scp -r "src data" "robot@${IP}:${DESTINATION_FOLDER}"
sshpass -p "$PASSWORD" rsync -rui --filter=":- sync-blacklist.txt" . "robot@${IP}:${DESTINATION_FOLDER}"
