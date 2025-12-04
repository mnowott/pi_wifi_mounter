# Manual usage workflow

Insert your SD card (e.g. using a USB card reader).

Make sure it’s mounted somewhere (e.g. /media/pi/SDCARD or /mnt/sdcard).

If your headless system does not auto-mount, you can mount manually:

sudo mkdir -p /mnt/sdcard
sudo mount /dev/sda1 /mnt/sdcard    # adjust device if needed


Ensure the SD card root contains wifi.json as specified.

Run:
```bash
sudo sync_s3_from_sd.py
```

The script will:

* find the filesystem with wifi.json
* create /path/to/sdcard/s3_folder if it doesn’t exist
* sync s3://<your-bucket> into that s3_folder.

# Useful commands

Check timer status

sudo systemctl status sd-s3-sync.timer


Check the last runs / logs of the sync job

journalctl -u sd-s3-sync.service --no-pager -n 50


Trigger a run immediately

sudo systemctl start sd-s3-sync.service