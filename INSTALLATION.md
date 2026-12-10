# Install PROJECT ECHO

## Windows

You'll need Windows 10 or 11, Python 3.11 or newer, and a writable folder for the project. You only need LM Studio if you want Echo to generate replies. Node.js is not required.

### Set up the PC

1. Put the project folder somewhere you can write to.
2. If you plan to connect an iPhone, first set your trusted home Wi-Fi network to **Private** in Windows: **Settings > Network & Internet > Wi-Fi > your connected network > Network profile type > Private**.
3. Run `setup_echo.bat`. For iPhone access, right-click it and choose **Run as administrator**; that lets it add a firewall rule for devices on your local network. The rule applies only while Windows treats the network as Private.
4. Setup makes a project-local Python environment, installs the pinned dependencies, and asks you to create an app password if needed.
5. Open LM Studio, install a chat model, and turn on its local server.
6. Run `start_echo.bat`. Keep that window open; it prints Echo's HTTPS address and the iPhone certificate-profile address.

Open the HTTPS address on the PC to sign in. Use the password you chose during setup.

### Connect an iPhone

1. Connect the iPhone to the same trusted Wi-Fi as the PC.
2. In Safari, open the `.mobileconfig` address printed by `start_echo.bat`.
3. Allow the profile download. In Settings, open **Profile Downloaded** and install **Project Echo Local Root CA**.
4. Go to **Settings > General > About > Certificate Trust Settings** and turn on full trust for that certificate.
5. Open Echo's HTTPS address in Safari and sign in.

This certificate is generated for this installation. Don't share the private key, and remove the iPhone trust profile when you no longer use Echo. Don't bypass certificate warnings.

### Stop or change your password

Run `stop_echo.bat`, or press Ctrl+C in the server window. To choose a new password, run `reset_password.bat`; it stops Echo, asks for the new password twice without displaying what you type, then starts Echo again. `make_password.bat` does first-time setup, and routes to password reset if a hash already exists.

## macOS and Linux

The batch files and firewall setup are Windows-only. These manual commands may work on macOS or Linux, but those platforms have not been fully tested:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r backend/requirements-lock.txt
python scripts/make_password.py
python -m backend.serve
```

The server looks for a private IPv4 address and starts HTTPS. Set up your system firewall to allow ports 8000 and 8443 only on a trusted local network. Press Ctrl+C to stop the server.

## If something doesn't work

- **Echo can't find a network address:** connect the computer to Wi-Fi or Ethernet. If it chooses the wrong adapter, set `ECHO_LAN_IP` for the server process.
- **A port is already in use:** close the other program using port 8000 or 8443, then start Echo again.
- **The iPhone can't connect:** check that both devices are on the same Wi-Fi, Windows marks it Private, and setup added the firewall rule.
- **Safari warns about the certificate:** install the current certificate profile and turn on full trust. Don't continue past a certificate warning. If the PC's Wi-Fi address changed, restart Echo and use the new addresses it prints.
- **No models appear:** start the LM Studio local server, then refresh Model Manager in Echo.
- **You can't sign in:** run `reset_password.bat` and choose a new password.

