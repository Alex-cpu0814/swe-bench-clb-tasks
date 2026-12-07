ARG ANACONDA_VERSION=2.4.1
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN sed -i 's|^mirrorlist=|#mirrorlist=|g; s|^#baseurl=http://mirror.centos.org/centos/\$releasever/|baseurl=https://vault.centos.org/7.9.2009/|g' /etc/yum.repos.d/CentOS-Base.repo \
    && for attempt in 1 2 3; do \
         yum install -y bzip2 ca-certificates curl gcc gcc-c++ git java-1.8.0-openjdk-devel make patch tar which xz gzip && break; \
         test "$attempt" -lt 3 || exit 1; \
       done \
    && yum clean all \
    && rm -rf /var/cache/yum

RUN curl -fsSL --retry 3 "https://repo.anaconda.com/archive/Anaconda3-${ANACONDA_VERSION}-Linux-x86_64.sh" -o /tmp/anaconda.sh \
    && bash /tmp/anaconda.sh -b -p /opt/anaconda3 \
    && rm -f /tmp/anaconda.sh

ENV JAVA_HOME=/usr/lib/jvm/java-1.8.0-openjdk
ENV PATH=/opt/anaconda3/bin:${JAVA_HOME}/bin:${PATH}
ENV LD_LIBRARY_PATH=/opt/anaconda3/lib:${JAVA_HOME}/jre/lib/amd64/server
ENV LC_ALL=C.UTF-8 LANG=C.UTF-8
