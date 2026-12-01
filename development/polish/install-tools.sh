#!/usr/bin/env bash
set -euo pipefail
# All workflows use native DASM, not a substitute assembler.
sudo sed -i 's|https\?://security.ubuntu.com/ubuntu|https://archive.ubuntu.com/ubuntu|g' /etc/apt/sources.list.d/ubuntu.sources
sudo apt-get -o Acquire::Retries=4 update -qq
if ! sudo apt-get -o Acquire::Retries=4 install -y -qq dasm; then
  for mirror in https://archive.ubuntu.com/ubuntu https://mirrors.edge.kernel.org/ubuntu https://mirrors.mit.edu/ubuntu; do
    if curl --fail --location --retry 2 --connect-timeout 15 --max-time 60 "$mirror/pool/universe/d/dasm/dasm_2.20.15~20201109+really2.20.14.1-2_amd64.deb" -o /tmp/cabin-dasm.deb && sudo dpkg -i /tmp/cabin-dasm.deb; then break; fi
  done
fi
command -v dasm
sudo apt-get -o Acquire::Retries=4 install -y -qq "$@"
