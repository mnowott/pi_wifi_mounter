# 1. Update packages
sudo apt update

# 2. Install awscli and Python (likely already there, but just in case)
sudo apt install -y awscli python3 git

# 3. Clone your repo (example)
cd /opt
sudo git clone https://your.git.server/your-repo.git
cd your-repo

# 4. Install the sync script into /usr/local/bin
sudo cp scripts/sync_s3_from_sd.py /usr/local/bin/sync_s3_from_sd.py
sudo chmod +x /usr/local/bin/sync_s3_from_sd.py

# 5. Install systemd service + timer
sudo cp systemd/sd-s3-sync.service /etc/systemd/system/sd-s3-sync.service
sudo cp systemd/sd-s3-sync.timer   /etc/systemd/system/sd-s3-sync.timer

# 6. Reload systemd and enable the timer (runs every 15 minutes)
sudo systemctl daemon-reload
sudo systemctl enable --now sd-s3-sync.timer

echo "Installation complete. #####"
echo "Installed sync_s3_from_sd.py to /usr/local/bin/"
echo "Systemd service: sd-s3-sync.service"
echo "Systemd timer:   sd-s3-sync.timer (runs every 15 minutes)"
echo "You can run a manual sync using: sudo /usr/local/bin/sync_s3_from_sd.py"
echo "You can inspect timer status with: sudo systemctl status sd-s3-sync.timer"
