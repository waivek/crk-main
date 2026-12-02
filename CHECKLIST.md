# New VPS

## Secure SSH access
```bash
ssh-copy-id vivek@HOST                       # from your machine
sudo sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/; s/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
sudo systemctl reload ssh
sudo ufw allow OpenSSH && sudo ufw enable    # tunnel needs no inbound ports
```

## Install uv
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh && exec $SHELL
```

## Install node
```bash
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo bash - && sudo apt install -y nodejs
```

## Install gh
```bash
sudo apt install -y gh && gh auth login
```

## Clone + test
```bash
gh repo clone waivek/crk-main ~/crk-main && cd ~/crk-main
uv sync && uv run pytest tools/todo/tests -q
```

## uv dependencies
Installed by `uv sync` (from `pyproject.toml`):
- `flask`, `flask-cors`, `gunicorn`: web app
- `requests`, `bs4`, `box`: cookie scrapers
- `pytest` (dev)

## Copy data (optional)
```bash
rsync -a OLD_HOST:crk-main/tools/todo/data/ ~/crk-main/tools/todo/data/
```

## Run gunicorn
On a unix socket with a pidfile, like every site made from `~/site-template` (settings in
`gunicorn.conf.py`, read automatically). Run by systemd as `gunicorn@crk-main`
(`~/site-template/gunicorn@.service`): starts at boot, restarts after a crash.
```bash
sudo systemctl start gunicorn@crk-main                                # start
curl --unix-socket logs/gunicorn.sock http://localhost/              # → Hello, World!
kill -HUP $(cat logs/gunicorn.pid)                                   # reload after code changes
sudo systemctl stop gunicorn@crk-main                                 # stop (stays down)
```

## Install cloudflared
All the *.stardews.com sites share one remotely-managed tunnel, `stardews`: its routes live in
Cloudflare, with no config file. Install and connect it as in `~/site-template/INSTALL.md`
("Install cloudflared and connect the shared tunnel"). crk's route is
`crk.stardews.com → unix:/home/vivek/crk-main/logs/gunicorn.sock`; add it like any site (step 3 of `~/site-template/STEPS.md`)
if it's ever missing.
