"""gunicorn settings, loaded automatically from the working directory (the same as ~/site-template's).

Start:  sudo systemctl start gunicorn@crk-main   (systemd; also at boot)
Check:  curl --unix-socket logs/gunicorn.sock http://localhost/
Reload: kill -HUP $(cat logs/gunicorn.pid)     (after Python/template changes; no downtime)
Stop:   sudo systemctl stop gunicorn@crk-main
"""

# A unix socket instead of a port: the tunnel's route points at
# unix:/home/vivek/crk-main/logs/gunicorn.sock. gunicorn removes the socket on a clean stop and
# replaces a stale one left by a crash.
bind = "unix:logs/gunicorn.sock"
workers = 1
pidfile = "logs/gunicorn.pid"  # the master's pid, even under `uv run`
accesslog = "-"
