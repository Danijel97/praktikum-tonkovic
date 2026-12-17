FROM ubuntu:24.04

RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
       openssh-server python3 python3-apt \
    && mkdir -p /run/sshd /root/.ssh \
    && chmod 700 /root/.ssh \
    && ssh-keygen -A \
    && rm -rf /var/lib/apt/lists/*

EXPOSE 22 80

CMD ["/bin/sh", "-c", "install -m 600 /run/lab-key.pub /root/.ssh/authorized_keys && exec /usr/sbin/sshd -D -e"]
