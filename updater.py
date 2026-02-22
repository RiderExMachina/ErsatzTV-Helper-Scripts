## Ersatz Updater
import requests, json, os, tarfile, subprocess
from getpass import getpass

cacheFile = "cache.json"
tempFolder = os.path.join("/tmp", "estv")

def process_update(folder):
    def send(msg):
        subprocess.run(f"echo {password} | {msg}")

    print("The update process requires elevated permissions. Please input your password (or leave blank if running as root):")
    password = getpass()

    ## Test Password

    print("Stopping ersatz service")
    send("sudo systemctl stop ersatz")
    print("Deleting old backup")
    send("sudo rm -rf /opt/ErsatzTV /opt/ErsatzTV_old")
    print("Backing up existing install")
    send("sudo mv /opt/ErsatzTV /opt/ErsatzTV_old")
    print("Installing update")
    send(f"sudo mv {folder} /opt/ErsatzTV")
    print("Restarting ersatz service")
    send("sudo systemctl start ersatz")



def download_update(url):
    if not os.path.isdir(tempFolder):
        os.mkdir(tempFolder)
    data = requests.get(url).json()

    update_name = data["name"]
    update_url = data["browser_download_url"]

    archive = os.path.join(tempFolder, update_name)
    if not os.path.isfile(archive):
        print(f"Downloading update, please be patient...")
        with open(archive, 'wb') as cmpfile:
            cmpfile.write(requests.get(update_url).content)
        print("Done!")
    else:
        print("Update seems to have already been previously updated.")

    archive_file = tarfile.open(archive)
    archive_file.extractall()
    archive_file.close()

    folder = update_name.split(".")[0]
    process_update(folder)


def checker():
    url = "https://api.github.com/repos/ErsatzTV/ErsatzTV/releases"
    information = requests.get(url).json()

    latest = information[0]
    for asset in latest["assets"]:
        if "linux-x64" in asset["name"]:
            tarballURL = asset["url"]
    release = latest['tag_name']

    return release, tarballURL

def load_cached():
    with open(cacheFile, 'r') as config:
        savedData = json.load(config)

    return savedData

def save_cached(data):
    with open(cacheFile+".new", 'w') as config:
        json.dump(data, config, indent=4)

def queue_update(old, new):
    print("Update has been detected!")
    print("Current version: {}\nUpdated Version: {}".format(old, new))
    affirmative = ["yes", "y", ""]
    negative = ["no", "n"]
    update = input("\nWould you like to update [Y/n]?\n->")

    if update.lower() in affirmative:
        answer = True
    if update.lower() in negative:
        answer = False

    return answer


def main():
    if os.path.isfile(cacheFile):
        cached = load_cached()
    else:
        cached = 0
    latest, url = checker()

    if cached != latest:
        if queue_update(cached, latest):
            download_update(url)
            save_cached(latest)
        else:
            print("Download appears to have failed. Please try again manually.")
    else:
        print("No update located.")

if __name__ == "__main__":
    main()
