IP="robot@10.42.0.27"
PASSWORD="maker"
DESTINATION_FOLDER="~/code"

sshpass -p "$PASSWORD" scp -r "src" "${IP}:${DESTINATION_FOLDER}"
# sshpass -p "$PASSWORD" scp -r "data" "${IP}:${DESTINATION_FOLDER}"
# sshpass -p "$PASSWORD" rsync -rui -f=":- sync-blacklist.txt" . "${IP}:${DESTINATION_FOLDER}"
