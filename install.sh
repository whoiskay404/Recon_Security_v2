#!/bin/bash

echo "[+] Installing recon.py dependencies..."

sudo apt update
sudo apt install golang -y
pip install requests colorama tqdm dnspython

go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/projectdiscovery/httpx/cmd/httpx@latest
go install github.com/projectdiscovery/katana/cmd/katana@latest
go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest

export PATH=$PATH:$(go env GOPATH)/bin

echo "[+] Installation complete!"
